#cobol_go_away.py
import re, os
from cobol_runtime import RT_GOTO, RT_RECORD, RT_HELPERS, RT_NUMARRAY, RT_TEXTARRAY, RT_FILE as CSHARP_FILE_CLASS
from cobol_cics import parse_bms, BMS_PATHS, cics_runtime, find_mapset

PIC_CHARS = r"[A-Z0-9()$,+\-*/]+(?:\.[A-Z0-9()$,+\-*/]+)*"   # a PICTURE string; a period only counts when picture characters follow it

def expand_pic(pic):
    """9(3) -> 999, upper-cased."""
    return re.sub(r'(.)\((\d+)\)', lambda m: m.group(1) * int(m.group(2)), pic.upper())

def is_edited_pic(pic):
    """Numeric-edited picture (Z * $ + - , . B 0 / CR DB): it holds formatted text, not a number."""
    if not pic:
        return False
    p = expand_pic(pic)
    if 'X' in p or 'A' in p:
        return False
    return re.search(r'[Z*$,.+\-B/0]|CR|DB', p) is not None

def map_pic_to_csharp(pic):
    pic = pic.upper()
    if is_edited_pic(pic):
        return "string"
    if "X" in pic:
        return "string"
    elif "V" in pic:
        return "decimal"
    elif "9" in pic:
        digits = 0
        for m in re.finditer(r'9(?:\((\d+)\))?', pic):
            digits += int(m.group(1)) if m.group(1) else 1
        return "long" if digits > 9 else "int"
    return "string"

def add_decimal_suffix(expr):
    return re.sub(r'(?<![\w.])(\d+\.\d+)(?![\w.])', r'\1M', expr)

def rewrite_text_order(cond):
    """C# can't order strings with < > <= >=. COBOL compares text by padding the shorter side with spaces."""
    lits = []

    def _mask(m):                                   # hide string literals so their contents are never touched
        lits.append(m.group(0))
        return f"\x01{len(lits) - 1}\x01"

    masked = re.sub(r'"[^"]*"', _mask, cond)
    opnd = (r'(?:\x01\d+\x01'
            r'|REC_\w+\.Get\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)'
            r'|[A-Za-z_]\w*)')

    def _is_text(tok):
        return tok.startswith('\x01') or '.Get(' in tok or tok.upper() in PROP_MAP

    def _r(m):
        l, op, r = m.group('l'), m.group('op'), m.group('r')
        if _is_text(l) or _is_text(r):
            return f"CobolHelpers.Cmp({l}, {r}) {op} 0"
        return m.group(0)                           # plain numbers: leave alone

    masked = re.sub(rf'(?<![\w.])(?P<l>{opnd})\s*(?P<op><=|>=|<|>)\s*(?P<r>{opnd})', _r, masked)
    return re.sub(r'\x01(\d+)\x01', lambda m: lits[int(m.group(1))], masked)

def fix_not(cond):
    """COBOL NOT in conditions: NOT cond-name, NOT (..), NOT a = b, and a NOT > b. Quoted text is left alone."""
    lits = []

    def _mask(m):
        lits.append(m.group(0))
        return f"\x01{len(lits) - 1}\x01"

    c = re.sub(r"'[^']*'|\"[^\"]*\"", _mask, cond)
    c = re.sub(r'\bNOT\s*>=', '<', c, flags=re.IGNORECASE)          # a NOT >= b  ->  a < b
    c = re.sub(r'\bNOT\s*<=', '>', c, flags=re.IGNORECASE)
    c = re.sub(r'\bNOT\s*>(?!=)', '<=', c, flags=re.IGNORECASE)      # a NOT > b   ->  a <= b
    c = re.sub(r'\bNOT\s*<(?!=)', '>=', c, flags=re.IGNORECASE)
    c = re.sub(r'\bNOT\s*={1,2}', '!=', c, flags=re.IGNORECASE)      # a NOT = b   ->  a != b
    opnd = (r'(?:\x01\d+\x01'
            r'|REC_\w+\.Get\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)'
            r'|-?\d+(?:\.\d+)?M?'
            r'|[A-Za-z_]\w*(?:\[[^\]]*\])?)')
    c = re.sub(rf'\bNOT\s+({opnd}\s*(?:==|!=|<=|>=|<|>)\s*{opnd})', r'!(\1)', c, flags=re.IGNORECASE)
    c = re.sub(r'\bNOT\s*\(', '!(', c, flags=re.IGNORECASE)          # NOT ( ... )
    c = re.sub(r'\bNOT\s+(?=[A-Za-z_])', '!', c, flags=re.IGNORECASE)  # NOT cond-name
    return re.sub(r'\x01(\d+)\x01', lambda m: lits[int(m.group(1))], c)

def pad_text_compares(cond):
    """COBOL pads the shorter side with spaces when comparing text, so pad literals to the field's length."""
    cond = fix_not(cond)
    def _pad(name, lit):
        info = PROP_MAP.get(name.upper())
        if lit in (r'\0', r'\u00FF'):               # LOW-VALUES / HIGH-VALUES: repeat to the field's length
            n = info[2] if info else LEN_MAP.get(name.upper())
            return lit * n if n else lit
        if info and len(lit) < info[2]:
            return lit.ljust(info[2])
        return lit
    cond = re.sub(r'\b([A-Za-z][A-Za-z0-9_]*)\s*(==|!=)\s*"([^"]*)"',
                  lambda m: f'{m.group(1)} {m.group(2)} "{_pad(m.group(1), m.group(3))}"', cond)
    cond = re.sub(r'"([^"]*)"\s*(==|!=)\s*([A-Za-z][A-Za-z0-9_]*)\b',
                  lambda m: f'"{_pad(m.group(3), m.group(1))}" {m.group(2)} {m.group(3)}', cond)
    idx = r'\[(?:[^\[\]]|\[[^\[\]]*\])*\]'
    def _padel(name, lit):
        occ = TEXTOCC_MAP.get(name.upper())
        n = occ[4] if occ else None
        if lit in (r'\0', r'\u00FF'):
            return lit * n if n else lit
        if n and len(lit) < n:
            return lit.ljust(n)
        return lit
    cond = re.sub(r'\b([A-Za-z][A-Za-z0-9_]*)(' + idx + r')\s*(==|!=)\s*"([^"]*)"',
                  lambda m: f'{m.group(1)}{m.group(2)} {m.group(3)} "{_padel(m.group(1), m.group(4))}"', cond)
    cond = re.sub(r'"([^"]*)"\s*(==|!=)\s*\b([A-Za-z][A-Za-z0-9_]*)(' + idx + r')',
                  lambda m: f'"{_padel(m.group(3), m.group(1))}" {m.group(2)} {m.group(3)}{m.group(4)}', cond)
    return rewrite_text_order(cond)

def normalize_strings(text):
    def _replace(m):
        inner = m.group(1).replace('"', '\\"')
        return '"' + inner + '"'
    return pad_text_compares(re.sub(r"'([^']*)'", _replace, text))

def replace_figurative_constants(text):
    text = re.sub(r'\bZEROES\b', '0', text, flags=re.IGNORECASE)
    text = re.sub(r'\bZEROS\b', '0', text, flags=re.IGNORECASE)
    text = re.sub(r'\bZERO\b', '0', text, flags=re.IGNORECASE)
    text = re.sub(r'\bSPACES\b', '" "', text, flags=re.IGNORECASE)
    text = re.sub(r'\bSPACE\b', '" "', text, flags=re.IGNORECASE)
    text = re.sub(r'(?<![\w-])LOW[-_]VALUES?(?![\w-])', lambda m: '"\\0"', text, flags=re.IGNORECASE)
    text = re.sub(r'(?<![\w-])HIGH[-_]VALUES?(?![\w-])', lambda m: '"\\u00FF"', text, flags=re.IGNORECASE)
    return text

def split_display_tokens(content):
    """DISPLAY operands: "text", NAME, NAME(subscript or slice) (a space before the bracket is allowed), FUNCTION NAME(...)."""
    toks, i, n = [], 0, len(content)

    def past_bracket(j):                      # content[j] is '(': index just after its matching ')'
        depth = 0
        while j < n:
            if content[j] == '(':
                depth += 1
            elif content[j] == ')':
                depth -= 1
                if depth == 0:
                    return j + 1
            j += 1
        return n

    while i < n:
        m = re.match(r'"(?:[^"\\]|\\.)*"', content[i:])
        if m:
            toks.append(m.group(0))
            i += m.end()
            continue
        m = re.match(r'[A-Za-z0-9_.\-]+', content[i:])
        if not m:
            i += 1
            continue
        word = m.group(0)
        j = i + len(word)
        if word.upper() == 'FUNCTION':
            m2 = re.match(r'\s*[A-Za-z0-9\-]+\s*', content[j:])
            if m2 and j + m2.end() < n and content[j + m2.end()] == '(':
                e = past_bracket(j + m2.end())
                toks.append(content[i:e])
                i = e
                continue
        k = j
        while k < n and content[k] == ' ':
            k += 1
        if k < n and content[k] == '(':
            e = past_bracket(k)
            toks.append(word + content[k:e])      # drops the space before the bracket
            i = e
        else:
            toks.append(word)
            i = j
    return toks

def build_display_expr(content):
    content = normalize_strings(content)
    tokens = split_display_tokens(content)
    if not tokens:
        return None
    parts = []
    for tok in tokens:
        tok = tok.strip()
        if not tok:
            continue
        if tok.startswith('"'):
            parts.append(tok)
        elif re.fullmatch(r'-?\d+(\.\d+)?', tok):
            parts.append(tok + ('M' if '.' in tok else ''))
        elif re.match(r'FUNCTION\s', tok, re.IGNORECASE):
            fm = re.fullmatch(r'FUNCTION\s+([A-Za-z0-9\-]+)\s*\((.*)\)', tok, re.IGNORECASE | re.DOTALL)
            if not fm or fm.group(1).upper() != 'TRIM':
                return None                    # a FUNCTION we can't emulate: the caller leaves a visible TODO
            inner = fm.group(2).strip()
            mm = re.fullmatch(r'(.*?)\s+(LEADING|TRAILING)', inner, re.IGNORECASE | re.DOTALL)
            arg, how = (mm.group(1), mm.group(2).upper()[0]) if mm else (inner, 'B')
            arg_expr = build_display_expr(arg)
            if arg_expr is None:
                return None
            parts.append('CobolHelpers.Trim(' + arg_expr + ', "' + how + '", "' + TRIM_ALL_SPACES + '")')
        elif '(' in tok and ':' in tok:
            g = refmod_to_get(tok)
            if g == tok:                       # not buffer-backed: fall back to the whole field
                g = tok.split('(')[0].replace('-', '_')
            parts.append(f'CobolHelpers.CobolStr({g})')
        elif '(' in tok:                       # subscript: NAME(i)
            g = rewrite_subscripts(hyphens_to_underscores(tok))
            oc = OCCNUM_MAP.get(re.sub(r'\(.*$', '', hyphens_to_underscores(tok)).upper())
            if oc and oc[6]:
                parts.append(f'CobolHelpers.FmtNumS({g}, {oc[8]}, {oc[9]}, {"true" if SIGN_STYLE == "overpunch" else "false"})')
            elif oc:
                parts.append(f'CobolHelpers.FmtNum({g}, {oc[8]}, {oc[9]})')
            else:
                parts.append(f'CobolHelpers.CobolStr({g})')
        else:
            var = tok.replace('-', '_').replace('.', '_')
            info = NUM_MAP.get(var.upper())
            if info:
                if len(info) > 3 and info[3]:
                    parts.append(f'CobolHelpers.FmtNumS({var}, {info[0]}, {info[1]}, {"true" if SIGN_STYLE == "overpunch" else "false"})')
                else:
                    parts.append(f'CobolHelpers.FmtNum({var}, {info[0]}, {info[1]})')
            else:
                parts.append(f'CobolHelpers.CobolStr({var})')
    if len(parts) == 1:
        return parts[0]
    return " + ".join(parts)

def drop_qualifiers(text):
    """X OF Y [OF Z] name qualification: keep the leaf name X (assumes leaf names are unique). Quoted text is untouched."""
    parts = re.split(r"('[^']*'|\"[^\"]*\")", text)
    for i in range(0, len(parts), 2):             # even indexes are outside quotes
        parts[i] = re.sub(
            r'(?<![A-Za-z0-9-])((?!LENGTH\b|ADDRESS\b)[A-Za-z][A-Za-z0-9-]*)(?:\s+OF\s+[A-Za-z][A-Za-z0-9-]*)+',
            r'\1', parts[i], flags=re.IGNORECASE)
    return ''.join(parts)

def hyphens_to_underscores(text):
    """COBOL names use hyphens (WS-DATE); literals and arithmetic minus must be left alone."""
    parts = re.split(r"('[^']*'|\"[^\"]*\")", text)
    for i in range(0, len(parts), 2):          # even indexes are outside quotes
        parts[i] = re.sub(r'(?<=[A-Za-z0-9])-(?=[A-Za-z0-9])', '_', parts[i])
    return ''.join(parts)

def fix_para_name(name):
    n = name.replace('-', '_')
    if re.match(r'^\d', n):
        n = 'P_' + n
    return n

def clean_var(name):
    return name.strip().rstrip('.').replace('-', '_')

def rewrite_subscripts(text):
    def _replace(m):
        name = m.group(1)
        inner = m.group(2).strip()
        if ':' in inner:
            g = refmod_to_get(m.group(0))
            return g if g != m.group(0) else f'{name}'
        inner = inner.replace('-', '_')
        if re.fullmatch(r'\d+', inner):
            idx = int(inner) - 1
            return f'{name}[{idx}]'
        return f'{name}[(int)({inner}) - 1]'
    return re.sub(r'\b([A-Z][A-Z0-9_]*)\s*\(([^()]*)\)', _replace, text)

def rewrite_class_conditions(cond):
    # NOT must be handled first, and "IS" is optional (COBOL allows X NOT NUMERIC and X IS NOT NUMERIC)
    def _num(m):
        nm, idx, neg = m.group(1), m.group(2), bool(m.group(3))
        if idx is not None:                         # NAME(i) IS NUMERIC: one element of a numeric table
            if ':' in idx:                          # a slice: NAME(start:len) IS NUMERIC
                return ('!' if neg else '') + f'CobolHelpers.IsNumeric((object){nm}({idx.strip()}))'
            occ = OCCNUM_MAP.get(nm.upper())
            if not occ and nm.upper() in TEXTOCC_MAP and ':' not in idx:
                return ('!' if neg else '') + f'CobolHelpers.IsNumeric((object){nm}({idx.strip()}))'
            if not occ or ':' in idx:
                return m.group(0)
            rec, off, stride, cnt, ln, dec, sg, kind = occ[:8]
            t = f'REC_{rec}.IsNum({off} + ((int)({idx.strip()}) - 1) * {stride}, {ln}, {"true" if sg else "false"}, "{kind}")'
        elif nm.upper() in NUMBUF_MAP:              # buffer-backed number: test its raw bytes
            rec, off, sz, dec, sg, kind, ct = NUMBUF_MAP[nm.upper()]
            t = f'REC_{rec}.IsNum({off}, {sz}, {"true" if sg else "false"}, "{kind}")'
        else:                                       # text field (or not buffer-backed): old digit test
            t = f'CobolHelpers.IsNumeric((object){nm})'
        return ('!' if neg else '') + t
    return re.sub(r'\b([A-Z][A-Z0-9_-]*)(?:\s*\(([^()]*)\))?\s+(?:IS\s+)?(NOT\s+)?NUMERIC\b', _num, cond, flags=re.IGNORECASE)

def pic_bytes(pic, usage):
    """How many bytes a PIC clause occupies in memory."""
    p = re.sub(r'(.)\((\d+)\)', lambda m: m.group(1) * int(m.group(2)), pic.upper())
    if usage == "COMP-1":
        return 4
    if usage == "COMP-2":
        return 8
    if 'X' in p or 'A' in p:
        return len(p)
    if is_edited_pic(pic):                     # edited picture: every character position is one byte (V, S, P take none)
        return len(p) - p.count('V') - p.count('S') - p.count('P')
    digits = p.count('9')                      # S and V take no space
    if usage in ("COMP-3", "COMPUTATIONAL-3", "PACKED-DECIMAL"):
        return (digits + 2) // 2               # two digits per byte + sign nibble
    if usage in ("COMP", "COMP-4", "COMP-5", "COMPUTATIONAL", "BINARY"):
        return 2 if digits <= 4 else (4 if digits <= 9 else 8)
    return digits                              # plain DISPLAY: one byte per digit


def compute_layout(cobol_code):
    """Walk the DATA DIVISION and work out offset/size of every field inside its record."""
    fields = []
    by_name = {}
    stack = []          # currently open groups
    in_data = False
    buf = ""

    def close(g):
        item = g['item']
        one = g['cursor'] - g['start']
        item['one'] = one
        item['size'] = one * item['occurs']
        if stack and not item['redefines']:
            stack[-1]['cursor'] = item['offset'] + item['size']

    for ln in cobol_code.split('\n'):
        if len(ln) > 6 and ln[6] in '*/':
            continue
        head = ln[:6].strip()
        body = ln[7:] if (len(ln) > 7 and (head == '' or head.isdigit())) else ln
        s = body.strip()
        if not s or s.startswith('*'):
            continue
        up = s.upper()
        if "PROCEDURE DIVISION" in up:
            break
        if "DATA DIVISION" in up:
            in_data = True
            continue
        if not in_data:
            continue

        buf = (buf + ' ' + s).strip()
        if not buf.endswith('.'):
            continue                            # statement continues on the next line
        stmt, buf = buf, ""

        m = re.match(r'(\d{2})\s+([A-Z0-9][A-Z0-9-]*)\s*(.*?)\.$', stmt, re.IGNORECASE)
        if not m:
            continue
        level = int(m.group(1))
        if level in (66, 88):
            continue
        if level == 77:
            level = 1
        name, rest = m.group(2).upper(), m.group(3)

        rd = re.search(r'\bREDEFINES\s+([A-Z0-9-]+)', rest, re.IGNORECASE)
        pic = re.search(r'\bPIC(?:TURE)?\s+(?:IS\s+)?(' + PIC_CHARS + r')', rest, re.IGNORECASE)
        usage = re.search(r'\b(COMPUTATIONAL-[0-9]|COMP-[0-9]|PACKED-DECIMAL|COMPUTATIONAL|COMP|BINARY)\b',
                          rest, re.IGNORECASE)
        occ = re.search(r'\bOCCURS\s+(\d+)', rest, re.IGNORECASE)

        item = {
            'level': level, 'name': name,
            'redefines': rd.group(1).upper() if rd else None,
            'occurs': int(occ.group(1)) if occ else 1,
            'pic': pic.group(1) if pic else None,
            'usage': usage.group(1).upper() if usage else None,
            'sign_clause': bool(re.search(r'\bSIGN\b', rest, re.IGNORECASE)),
            'just': bool(re.search(r'(?<![\w-])JUST(?:IFIED)?(?![\w-])', rest, re.IGNORECASE)),
        }

        while stack and stack[-1]['level'] >= level:
            close(stack.pop())
        parent = stack[-1] if stack else None
        item['root'] = stack[0]['item']['name'] if stack else name
        item['in_occurs'] = item['occurs'] > 1 or any(g['item']['occurs'] > 1 for g in stack)
        item['has_value'] = bool(re.search(r'\bVALUES?\b', rest, re.IGNORECASE))
        ix_m = re.search(r'\bINDEXED\s+BY\s+(.+)$', rest, re.IGNORECASE)
        item['indexed'] = re.findall(r'[A-Z][A-Z0-9-]*', ix_m.group(1).upper()) if ix_m else []
        item['depending'] = bool(re.search(r'\bDEPENDING\b', rest, re.IGNORECASE))
        vm = re.search(r'''\bVALUES?\s+(?:(?:IS|ARE)\s+)?((?:ALL\s+)?(?:'[^']*'|"[^"]*"|[A-Z0-9+\-.]+))''', rest, re.IGNORECASE)
        item['value'] = vm.group(1) if vm else None

        if level == 1:
            offset = 0
        elif item['redefines'] and item['redefines'] in by_name:
            offset = by_name[item['redefines']]['offset']
        else:
            offset = parent['cursor'] if parent else 0

        item['offset'] = offset
        item['depth'] = len(stack)
        fields.append(item)
        by_name[name] = item

        if item['pic'] is None:                 # group item: size known once it closes
            stack.append({'level': level, 'start': offset, 'cursor': offset, 'item': item})
        else:
            one = pic_bytes(item['pic'], item['usage'])
            item['one'] = one
            item['size'] = one * item['occurs']
            if parent and not item['redefines']:
                parent['cursor'] = offset + item['size']

    while stack:
        close(stack.pop())
    owners, top = {}, None            # a REDEFINES may be longer than what it redefines: the buffer must fit the longest
    for f in fields:
        if f['level'] == 1:
            top = owners.get(f['redefines'], f) if f['redefines'] else f
            owners[f['name']] = top
        if top:
            top['buf'] = max(top.get('buf', 0), f['offset'] + f['size'])
    return fields


def format_layout(fields):
    if not fields:
        return ""
    out = "    // --- Record layouts: @offset len bytes (calculated from the DATA DIVISION) ---\n"
    for f in fields:
        extra = ""
        if f['occurs'] > 1:
            extra += f" OCCURS {f['occurs']} (x{f['one']})"
        if f['redefines']:
            extra += f" REDEFINES {f['redefines']}"
        out += f"    //   {'  ' * f['depth']}{f['level']:02d} {f['name']}  @{f['offset']} len {f['size']}{extra}\n"
    return out + "\n"

def emit_record_buffers(fields):
    roots = [f for f in fields if f['level'] == 1]
    if not roots:
        return ""
    out = "    // --- Record buffers: one per 01-level record (REDEFINES shares the same buffer) ---\n"
    seen = set()
    for f in roots:
        cs = f['name'].replace('-', '_')
        if f['redefines'] and f['redefines'] in seen:
            out += f"    public static CobolRecord REC_{cs} = REC_{f['redefines'].replace('-', '_')};\n"
        else:
            out += f"    public static CobolRecord REC_{cs} = new CobolRecord({max(f['size'], f.get('buf', 0))});\n"
        seen.add(f['name'])
    return out + "\n"

PROP_MAP = {}
INIT_MAP = {}
NUM_MAP = {}
TYPE_MAP = {}
COND88 = {}
LEN_MAP = {}   # text field/group name -> size in bytes (used to fill figurative constants)
EDIT_MAP = {}   # numeric-edited field name -> its expanded picture
JUST_MAP = {}   # JUSTIFIED RIGHT fields: name -> size
TRIM_ALL_SPACES = ""   # what FUNCTION TRIM gives for an all-space argument: "" (zero length) or " " (one space, which some compilers do)
COPY_PATHS = [        # where COPY looks, after the folder of the .cbl file itself
    ".",
    r"C:\Users\shiv jain\Coding_Projects\aws-mainframe-modernization-carddemo\app\cpy",
    r"C:\Users\shiv jain\Coding_Projects\aws-mainframe-modernization-carddemo\app\cpy-bms",
]
COPY_WARNINGS = []
BINARY_FILES = {"EXPFILE"}   # ASSIGN names handled as fixed-length binary records (no line breaks): files whose records hold COMP / COMP-3 bytes
FILE_MAP = {          # ASSIGN TO name -> the real data file on disk
    "DALYTRAN": r"C:\Users\shiv jain\Coding_Projects\aws-mainframe-modernization-carddemo\app\data\ASCII\dailytran.txt",
    "CARDXREF": r"C:\Users\shiv jain\Coding_Projects\aws-mainframe-modernization-carddemo\app\data\ASCII\cardxref.txt",
    "TCATBALF": r"C:\Users\shiv jain\Coding_Projects\aws-mainframe-modernization-carddemo\app\data\ASCII\tcatbal.txt",
    "TRANTYPE": r"C:\Users\shiv jain\Coding_Projects\aws-mainframe-modernization-carddemo\app\data\ASCII\trantype.txt",
    "TRANCATG": r"C:\Users\shiv jain\Coding_Projects\aws-mainframe-modernization-carddemo\app\data\ASCII\trancatg.txt",
    "DISCGRP": r"C:\Users\shiv jain\Coding_Projects\aws-mainframe-modernization-carddemo\app\data\ASCII\discgrp.txt",
    "TRANFILE": "tranfile.txt",
    "TRANREPT": "tranrept.txt",
    "DATEPARM": "dateparm.txt",
    "ACCTFILE": r"C:\Users\shiv jain\Coding_Projects\aws-mainframe-modernization-carddemo\app\data\ASCII\acctdata.txt",
    "CARDFILE": r"C:\Users\shiv jain\Coding_Projects\aws-mainframe-modernization-carddemo\app\data\ASCII\carddata.txt",
    "XREFFILE": r"C:\Users\shiv jain\Coding_Projects\aws-mainframe-modernization-carddemo\app\data\ASCII\cardxref.txt",
    "CUSTFILE": r"C:\Users\shiv jain\Coding_Projects\aws-mainframe-modernization-carddemo\app\data\ASCII\custdata.txt",
}
BINARY_TRUNCATE = True   # COMP / BINARY fields cut extra high digits down to the PIC size on every store (IBM's TRUNC(STD), GnuCOBOL's default). False lets the full binary range through (IBM's TRUNC(BIN)). Compilers differ, so it's a switch. COMP-5 is always native binary and never cut.
BUILTIN_COPYBOOKS = {"DFHAID", "DFHBMSCA"}   # emulated by the translator itself (attention keys): never pasted in
DFHRESP_VALUES = {   # CICS response codes (EIBRESP values)
    'NORMAL': 0, 'ERROR': 1, 'EOF': 4, 'NOTFND': 13, 'DUPREC': 14, 'DUPKEY': 15, 'INVREQ': 16,
    'IOERR': 17, 'NOSPACE': 18, 'NOTOPEN': 19, 'ENDFILE': 20, 'ILLOGIC': 21, 'LENGERR': 22,
    'QZERO': 23, 'ITEMERR': 26, 'PGMIDERR': 27, 'MAPFAIL': 36, 'INVMPSZ': 38, 'NOTAUTH': 70,
    'DISABLED': 84,
}
AID_CHARS = {'DFHENTER': "'", 'DFHCLEAR': '_', 'DFHPA1': '%', 'DFHPA2': '>', 'DFHPA3': ','}   # DFHAID copybook keys
for _i, _ch in enumerate("123456789:#@ABCDEFGHI", 1):
    AID_CHARS[f'DFHPF{_i}'] = _ch
AID_CHARS.update({'DFHPF22': '\u00A2', 'DFHPF23': '.', 'DFHPF24': '<'})
AID_CHARS.update({'DFHBMPRO': '-', 'DFHBMPRF': '/', 'DFHBMASK': '0', 'DFHBMASF': '1', 'DFHBMASB': '8', 'DFHBMUNP': ' ',
                  'DFHBMUNN': '&', 'DFHBMBRY': 'H', 'DFHBMDAR': '<', 'DFHBMFSE': 'A', 'DFHBLUE': '1', 'DFHRED': '2',
                  'DFHPINK': '3', 'DFHGREEN': '4', 'DFHTURQ': '5', 'DFHYELLO': '6', 'DFHNEUTR': '7'})   # DFHBMSCA
SIGN_STYLE = "leading"   # how DISPLAY shows a signed number: "leading" (+005 / -005) or "overpunch" (IBM style: sign folded into the last digit)
FIGURATIVE = {   # figurative constant -> the C# char it repeats
    'SPACE': "' '", 'SPACES': "' '", 'ZERO': "'0'", 'ZEROS': "'0'", 'ZEROES': "'0'",
    'LOW-VALUE': "'\\0'", 'LOW-VALUES': "'\\0'", 'HIGH-VALUE': "'\\u00FF'", 'HIGH-VALUES': "'\\u00FF'",
    'QUOTE': "'\"'", 'QUOTES': "'\"'",
}
def refmod_to_get(text):
    """Replace NAME(start:len) slice reads with REC_x.Get(...) when NAME is buffer-backed."""
    def _fix(s):
        return re.sub(r'(?<=\w)-(?=\w)', '_', s.strip())
    def _r(m):
        nm = m.group(1).replace('-', '_')
        info = PROP_MAP.get(nm.upper())
        if not info:                                   # not buffer-backed (stub or plain numeric): slice its text
            num = NUM_MAP.get(nm.upper())
            if num and len(num) > 3 and num[3]:
                src = f'CobolHelpers.FmtNumS({nm}, {num[0]}, {num[1]}, {"true" if SIGN_STYLE == "overpunch" else "false"})'
            elif num:
                src = f'CobolHelpers.FmtNum({nm}, {num[0]}, {num[1]})'
            else:
                src = nm
            st, ln2 = _fix(m.group(2)), _fix(m.group(3))
            return f"CobolHelpers.Slice({src}, (int)({st}), (int)({ln2 if ln2 else -1}))"
        rec, off, fld_len = info
        start, ln = _fix(m.group(2)), _fix(m.group(3))
        length = ln if ln else f"{fld_len} - ({start}) + 1"
        return f"REC_{rec}.Get((int)({off} + ({start}) - 1), (int)({length}))"
    return re.sub(r'\b([A-Z][A-Z0-9_-]*)\(([^:()]+):([^()]*)\)', _r, text, flags=re.IGNORECASE)

def build_prop_map(fields):
    """C#-style field name -> (root record, offset, length) for plain text fields we can back with a buffer."""
    props = {}
    root = None
    occurs_levels = []                     # levels of OCCURS groups we're currently inside
    for f in fields:
        if f['level'] == 1:
            root = f['name'].replace('-', '_')
            occurs_levels = []
        else:
            while occurs_levels and occurs_levels[-1] >= f['level']:
                occurs_levels.pop()
        inside_occurs = bool(occurs_levels) or f['occurs'] > 1
        if f['occurs'] > 1:
            occurs_levels.append(f['level'])
        pic = f['pic']
        if (pic is not None and f['name'] != 'FILLER' and not is_edited_pic(pic)
                and 'X' not in pic.upper() and 'A' not in pic.upper()):
            TYPE_MAP[f['name'].replace('-', '_').upper()] = map_pic_to_csharp(pic)
        is_text = pic is None or 'X' in pic.upper() or 'A' in pic.upper() or is_edited_pic(pic)   # pic None = group item
        if is_text and not inside_occurs and f['name'] != 'FILLER':
            props[f['name'].replace('-', '_').upper()] = (root, f['offset'], f['size'])
    return props

def build_init_map(fields):
    """For every record/field name: the C# statements that implement COBOL's INITIALIZE for it."""
    out = {}
    for i, f in enumerate(fields):
        members = []
        for g in fields[i + 1:]:
            if g['level'] <= f['level']:
                break
            members.append(g)
        if f['pic'] is not None:
            members = [f]
        stmts = []
        rec = f['root'].replace('-', '_')
        if f['pic'] is None:                   # group: blank its whole region of the buffer
            stmts.append(f'REC_{rec}.Set({f["offset"]}, {f["size"]}, "");')
        for m in members:
            if m['pic'] is None or m['name'] == 'FILLER':
                continue
            nm = m['name'].replace('-', '_')
            is_text = 'X' in m['pic'].upper() or 'A' in m['pic'].upper()
            if m['in_occurs']:
                stmts.append(f"{nm}.Clear();" if (nm.upper() in OCCNUM_MAP or nm.upper() in TEXTOCC_MAP) else f"Array.Clear({nm}, 0, {nm}.Length);")
            elif is_edited_pic(m['pic']):          # numeric-edited: INITIALIZE gives the edited zero
                ep = expand_pic(m['pic'])
                stmts.append(f'{nm} = CobolHelpers.Edit(0M, "{ep}");')
            elif not is_text:
                stmts.append(f"{nm} = 0;")
            elif m['has_value']:
                stmts.append(f"{nm} = new string(' ', {m['size']});")
            elif f['pic'] is not None:         # a lone text field backed by the buffer
                stmts.append(f'{nm} = "";')
        out[f['name'].replace('-', '_').upper()] = stmts
    return out

def keeps_pic_limit(usage):
    """Does a store into this field cut high-order digits down to the PIC size?"""
    if usage in ("COMP-5", "COMPUTATIONAL-5"):
        return False
    if usage in ("COMP", "COMP-4", "COMPUTATIONAL", "COMPUTATIONAL-4", "BINARY"):
        return BINARY_TRUNCATE
    return True            # plain DISPLAY, COMP-3, PACKED-DECIMAL

def build_num_map(fields):
    """Plain unsigned DISPLAY numerics: NAME -> (integer digits, decimal digits)."""
    out = {}
    for f in fields:
        pic = f['pic']
        if pic is None or not keeps_pic_limit(f['usage']) or f['in_occurs'] or f['name'] == 'FILLER' or is_edited_pic(pic):
            continue
        p = re.sub(r'(.)\((\d+)\)', lambda m: m.group(1) * int(m.group(2)), pic.upper())
        if 'X' in p or 'A' in p:                    # text fields: not numeric
            continue
        left, _, right = p.partition('V')
        out[f['name'].replace('-', '_').upper()] = (left.count('9'), right.count('9'), map_pic_to_csharp(pic), 'S' in p)
    return out

def build_len_map(fields):
    """Text fields and groups (not inside OCCURS): NAME -> size in bytes."""
    out = {}
    for f in fields:
        if f['name'] == 'FILLER' or f['in_occurs']:
            continue
        pic = f['pic']
        if pic is None or 'X' in pic.upper() or 'A' in pic.upper() or is_edited_pic(pic):
            out[f['name'].replace('-', '_').upper()] = f['size']
    return out

def cics_names(text):
    """DFHRESP(NAME) -> its numeric code. An unknown name becomes DFHRESP_NAME, so the C# build names it loudly."""
    def _r(m):
        nm = m.group(1).upper()
        return str(DFHRESP_VALUES[nm]) if nm in DFHRESP_VALUES else "DFHRESP_" + nm.replace('-', '_')
    return re.sub(r'\bDFHRESP\s*\(\s*([A-Za-z0-9-]+)\s*\)', _r, text, flags=re.IGNORECASE)

SEARCH_VERBS = ('DISPLAY', 'MOVE', 'ADD', 'SUBTRACT', 'MULTIPLY', 'DIVIDE', 'COMPUTE', 'PERFORM', 'SET', 'GO', 'STOP',
                'GOBACK', 'EXIT', 'CONTINUE', 'INITIALIZE', 'STRING', 'UNSTRING', 'INSPECT', 'ACCEPT', 'IF', 'EVALUATE',
                'READ', 'WRITE', 'OPEN', 'CLOSE', 'CALL', 'NEXT', 'EXEC', 'SEARCH')
SEARCH_VERB = re.compile(r'(?<![\w-])(?:' + '|'.join(SEARCH_VERBS) + r')(?![\w-])', re.IGNORECASE)
SEARCH_SPLIT = re.compile(r'(?<![\w-])(AT\s+END|WHEN|END-SEARCH)(?![\w-])', re.IGNORECASE)

def split_search_clauses(lines):
    # inside a SEARCH: SEARCH, AT END, WHEN cond, END-SEARCH and every inline statement go on their own lines
    out, in_proc, depth = [], False, 0
    for ln in lines:
        body = ln[7:] if (len(ln) > 7 and ln[:6].strip().isdigit()) else ln
        s = body.strip()
        if "PROCEDURE DIVISION" in s.upper():
            in_proc = True
        if not in_proc or not s or s.startswith('*') or (len(ln) > 6 and ln[6] in '*/'):
            out.append(ln)
            continue
        lits = []
        m = re.sub(r"'[^']*'|\"[^\"]*\"", lambda x: (lits.append(x.group(0)) or f"\x01{len(lits) - 1}\x01"), s)
        opens = re.match(r'SEARCH(?![\w-])', m, re.IGNORECASE) is not None
        pieces = [m]
        if opens or depth > 0:
            parts = SEARCH_SPLIT.split(m)
            pieces = [parts[0].strip()] if parts[0].strip() else []
            for i in range(1, len(parts), 2):
                d, t = re.sub(r'\s+', ' ', parts[i].upper()), parts[i + 1].strip()
                if d == 'WHEN':
                    vm = SEARCH_VERB.search(t)
                    cond, rest = (t[:vm.start()].strip(), t[vm.start():].strip()) if vm else (t, '')
                    pieces.append(('WHEN ' + cond) if cond else 'WHEN')
                    if rest:
                        pieces.append(rest)
                else:
                    pieces.append(d)
                    if t:
                        pieces.append(t)
            if len(pieces) > 1 and pieces[-1] == '.':
                pieces[-2:] = [pieces[-2] + '.']
        if len(pieces) <= 1:
            out.append(ln)
        else:
            for p in pieces:
                out.append(' ' * 11 + re.sub(r'\x01(\d+)\x01', lambda x: lits[int(x.group(1))], p))
        depth += (1 if opens else 0) - len(re.findall(r'(?<![\w-])END-SEARCH(?![\w-])', m, re.IGNORECASE))
        depth = 0 if m.rstrip().endswith('.') else max(0, depth)
    return out

def finish_search(st):
    # replace the //@SEARCH marker with the C# scan loop (every WHEN condition is known by now)
    if not st['ok']:
        return
    body = st['para']["body"]
    marker = f"            //@SEARCH {st['k']}"
    if marker not in body:
        return
    k, ix = st['k'], st['idx']
    step = ix + "++;" + ((" " + st['extra']) if st['extra'] else "")
    new = [f"            int _w{k} = 0;"]
    if st['all']:
        new.append(f"            {ix} = 1;")
    new.append(f"            while (_w{k} == 0 && {ix} >= 1 && {ix} <= {st['n']}) {{")
    for i, c in enumerate(st['conds'], 1):
        new.append(f"                {'if' if i == 1 else 'else if'} ({c}) _w{k} = {i};")
    new.append(f"                if (_w{k} == 0) {{ {step} }}")
    new.append("            }")
    at = body.index(marker)
    body[at:at + 1] = new

def open_braces(body):
    """How many C# blocks are still open in a paragraph body (quoted text and comment lines are ignored)."""
    depth = 0
    for ln in body:
        s = ln.strip()
        if s.startswith('//'):
            continue
        s = re.sub(r'"(?:[^"\\]|\\.)*"', '', s)
        depth += s.count('{') - s.count('}')
    return depth

def build_edit_map(fields):
    """Numeric-edited fields: NAME -> expanded picture (9(3) already written out as 999)."""
    out = {}
    for f in fields:
        if f['pic'] and f['name'] != 'FILLER' and not f['in_occurs'] and is_edited_pic(f['pic']):
            out[f['name'].replace('-', '_').upper()] = expand_pic(f['pic'])
    return out

def find_copybook(name, extra_dir=None):
    dirs = ([extra_dir] if extra_dir else []) + COPY_PATHS
    for d in dirs:
        for ext in ("", ".cpy", ".CPY", ".cbl", ".cob", ".copy", ".COPY"):
            p = os.path.join(d, name + ext)
            if os.path.isfile(p):
                return p
    return None

def expand_copybooks(code, src_dir=None, depth=0):
    """Paste the text of every COPY name. in place, like the real compiler. Problems become warnings, never silence."""
    if depth > 5:
        COPY_WARNINGS.append("COPY nesting deeper than 5 levels, the rest was left out")
        return code
    out = []
    for ln in code.split('\n'):
        if len(ln) > 6 and ln[6] in '*/':
            out.append(ln)
            continue
        text = ln[7:] if (len(ln) > 7 and ln[:6].strip().isdigit()) else ln
        stripped = text.strip()
        m = re.fullmatch(r'COPY\s+[\'"]?([A-Z0-9-]+)[\'"]?(\s+(?:OF|IN)\s+[A-Z0-9-]+)?(\s+REPLACING\b.*?)?\s*\.?',
                         stripped, re.IGNORECASE)
        if not m:
            if re.match(r'COPY\s', stripped, re.IGNORECASE):
                COPY_WARNINGS.append(f"could not read this COPY statement, it was left out: {stripped}")
            out.append(ln)
            continue
        name = m.group(1).upper()
        if name in BUILTIN_COPYBOOKS:
            out.append(ln)
            continue
        if m.group(3):
            COPY_WARNINGS.append(f"COPY {name} REPLACING is not supported yet, the copybook was NOT pasted")
            out.append(ln)
            continue
        path = find_copybook(name, src_dir)
        if not path:
            COPY_WARNINGS.append(f"copybook {name} not found, so its fields are undeclared (searched the .cbl folder and COPY_PATHS)")
            out.append(ln)
            continue
        with open(path, "r", errors="replace") as f:
            body = f.read()
        out.append("      * COPY " + name + " (pasted from " + path + ")")
        out.append(expand_copybooks(body, os.path.dirname(path), depth + 1).rstrip('\n'))
    return '\n'.join(out)

PACKED_USAGES = ("COMP-3", "COMPUTATIONAL-3", "PACKED-DECIMAL")
BINARY_USAGES = ("COMP", "COMP-4", "COMP-5", "COMPUTATIONAL", "BINARY")
OCCNUM_MAP = {}   # numeric table elements (one OCCURS level): name -> (record, offset, stride, count, bytes, decimals, signed, kind, int digits, dec digits)
TEXTOCC_MAP = {}   # text table elements (one OCCURS level): name -> (record, offset of element 1, bytes between elements, count, element length)
NUMBUF_MAP = {}   # COMP / COMP-3 field name -> (record, offset, bytes, decimals, signed, kind, C# type)

def build_numbuf_map(fields):
    """COMP / COMP-3 scalar fields: they live inside the record buffer as real packed / binary bytes."""
    out = {}
    for f in fields:
        pic = f['pic']
        if pic is None or f['name'] == 'FILLER' or f['in_occurs'] or is_edited_pic(pic):
            continue
        usage = f['usage']
        kind = "P" if usage in PACKED_USAGES else "B" if usage in BINARY_USAGES else ("D" if usage is None else None)
        p = expand_pic(pic)
        if kind is None or 'X' in p or 'A' in p:
            continue
        if kind == "D" and f.get('sign_clause'):
            COPY_WARNINGS.append(f"{f['name']} has a SIGN clause: its size and sign storage are not handled, it stays a plain variable")
            continue
        right = p.partition('V')[2]
        out[f['name'].replace('-', '_').upper()] = (f['root'].replace('-', '_'), f['offset'], f['size'],
                                                      right.count('9'), 'S' in p, kind, map_pic_to_csharp(pic))
    return out

def build_occnum_map(fields):
    # Numeric fields inside ONE level of OCCURS: they live in the record buffer like every other number.
    # NAME -> (record, offset of element 1, bytes between elements, count, bytes, decimals, signed, kind, int digits, dec digits)
    out = {}
    stack = []
    for f in fields:
        while stack and stack[-1]['level'] >= f['level']:
            stack.pop()
        chain = [g for g in stack if g['occurs'] > 1] + ([f] if f['occurs'] > 1 else [])
        if f['pic'] is None:
            stack.append(f)
            continue
        pic = f['pic']
        if f['name'] == 'FILLER' or not f['in_occurs'] or is_edited_pic(pic) or len(chain) != 1:
            continue
        usage = f['usage']
        kind = "P" if usage in PACKED_USAGES else "B" if usage in BINARY_USAGES else ("D" if usage is None else None)
        p = expand_pic(pic)
        if kind is None or 'X' in p or 'A' in p:
            continue
        if kind == "D" and f.get('sign_clause'):
            COPY_WARNINGS.append(f"{f['name']} has a SIGN clause: its size and sign storage are not handled, it stays a plain array")
            continue
        left, _, right = p.partition('V')
        o = chain[0]
        out[f['name'].replace('-', '_').upper()] = (f['root'].replace('-', '_'), f['offset'], o['one'], o['occurs'],
                                                      f['one'], right.count('9'), 'S' in p, kind, left.count('9'), right.count('9'))
    return out

def build_textocc_map(fields):
    # Text fields inside ONE level of OCCURS: they live in the record buffer like every other field.
    out = {}
    stack = []
    for f in fields:
        while stack and stack[-1]['level'] >= f['level']:
            stack.pop()
        chain = [g for g in stack if g['occurs'] > 1] + ([f] if f['occurs'] > 1 else [])
        if f['pic'] is None:
            stack.append(f)
            continue
        p = expand_pic(f['pic'])
        if f['name'] == 'FILLER' or not f['in_occurs'] or len(chain) != 1 or ('X' not in p and 'A' not in p):
            continue
        o = chain[0]
        out[f['name'].replace('-', '_').upper()] = (f['root'].replace('-', '_'), f['offset'], o['one'], o['occurs'], f['one'])
    return out

def convert_hex_literals(code):
    """X'1A2B' (or X"1A2B") -> a C# string of those bytes written as \\u escapes, so quote handling elsewhere never sees them."""
    def _r(m):
        h = m.group(2)
        return '"' + ''.join('\\u%04X' % int(h[i:i + 2], 16) for i in range(0, len(h), 2)) + '"'
    return re.sub(r'''(?<![\w'"-])[Xx](['"])((?:[0-9A-Fa-f]{2})+)\1''', _r, code)

def fit_expr(expr, info):
    """C# call that fits a value into a numeric field; signed fields keep their sign."""
    fn = "FitS" if len(info) > 3 and info[3] else "Fit"
    return f"CobolHelpers.{fn}({expr}, {info[0]}, {info[1]})"

def decimalize(expr):
    """Force C# decimal arithmetic: COBOL computes with decimals, so 7 / 2 must give 3.5, not 3."""
    def _d(m):
        if m.group('num'):
            lit = m.group('num')
            return lit if lit.endswith('M') else lit + 'M'
        return f"(decimal)({m.group(0)})"
    return re.sub(r'(?P<id>[A-Za-z_]\w*\[[^\]]*\]|[A-Za-z_]\w*)|(?P<num>\d+(?:\.\d+)?M?)', _d, expr)


def store_stmt(tgt_raw, expr):
    """C# statement that stores a decimal-valued expression into a COBOL numeric target, truncating like COBOL."""
    tgt = rewrite_subscripts(hyphens_to_underscores(tgt_raw.strip().rstrip('.')))
    ctype = TYPE_MAP.get(re.sub(r'\[.*$', '', tgt).upper())
    cast = f"({ctype})" if ctype in ("int", "long") else ""
    info = NUM_MAP.get(tgt.upper())
    if info:
        return f"{tgt} = {cast}{fit_expr(expr, info)};"
    return f"{tgt} = {cast}({expr});"

def expand_abbreviated(cond):
    """COBOL lets a condition omit repeated parts: X = A OR B means X = A OR X = B, and X > 5 AND < 9 means
    X > 5 AND X < 9. Only literals, numbers and figurative constants count as omitted-subject operands."""
    c = cond
    wb, we = r'(?<![\w-])', r'(?![\w-])'          # word edges that also respect hyphenated names
    for pat, rep in (
        (wb + r'GREATER(?:\s+THAN)?\s+OR\s+EQUAL(?:\s+TO)?' + we, '>='),
        (wb + r'LESS(?:\s+THAN)?\s+OR\s+EQUAL(?:\s+TO)?' + we, '<='),
        (wb + r'GREATER(?:\s+THAN)?' + we, '>'),
        (wb + r'LESS(?:\s+THAN)?' + we, '<'),
        (wb + r'NOT\s+EQUAL(?:\s+TO)?' + we, 'NOT ='),
        (wb + r'EQUAL(?:\s+TO)?' + we, '='),
        (wb + r'IS\s+(?=NOT' + we + r'|[<>=])', ''),
    ):
        c = re.sub(pat, rep, c, flags=re.IGNORECASE)
    spans = [(m.group(0), m.start(), m.end())
             for m in re.finditer(r"[()]|<=|>=|<>|[=<>]|[^\s()=<>]+", c)]
    ops = {'=', '<>', '<', '>', '<=', '>='}
    fig = {'SPACE', 'SPACES', 'ZERO', 'ZEROS', 'ZEROES', 'LOW-VALUE', 'LOW-VALUES',
           'HIGH-VALUE', 'HIGH-VALUES', 'QUOTE', 'QUOTES'}
    n = len(spans)

    def bare(t):
        return t.startswith('\x01') or re.fullmatch(r'-?\d+(?:\.\d+)?', t) is not None or t.upper() in fig

    def subject_start(end_i):
        k = end_i
        if spans[end_i][0] == ')':                      # subscript or slice: NAME ( ... )
            depth, j = 0, end_i
            while j >= 0:
                if spans[j][0] == ')':
                    depth += 1
                elif spans[j][0] == '(':
                    depth -= 1
                    if depth == 0:
                        break
                j -= 1
            if j < 1:
                return None
            k = j - 1
        name = spans[k][0]
        if name in ops or name in ('(', ')') or name.upper() in ('AND', 'OR', 'NOT'):
            return None
        if k >= 1 and spans[k - 1][0] in ('+', '-', '*', '/'):   # arithmetic subject: leave it alone
            return None
        return k

    inserts, subj = [], None
    for i, (t, s, e) in enumerate(spans):
        if t in ops:
            neg = i >= 1 and spans[i - 1][0].upper() == 'NOT'
            end_i = i - 2 if neg else i - 1
            prev = spans[end_i][0].upper() if end_i >= 0 else ''
            if prev in ('AND', 'OR') and subj is not None:      # subject omitted: keep it, take the new operator
                subj = (subj[0], ('NOT ' if neg else '') + t)
            else:
                subj = None
                if end_i >= 0:
                    st = subject_start(end_i)
                    if st is not None:
                        subj = (c[spans[st][1]:spans[end_i][2]], ('NOT ' if neg else '') + t)
        elif t.upper() in ('AND', 'OR') and subj is not None and i + 1 < n:
            nxt = spans[i + 1][0]
            after = spans[i + 2][0].upper() if i + 2 < n else None
            if bare(nxt) and (after is None or after in ('AND', 'OR', ')')):
                inserts.append((spans[i + 1][1], f"{subj[0]} {subj[1]} "))
            elif nxt in ops or (nxt.upper() == 'NOT' and after in ops):
                inserts.append((spans[i + 1][1], f"{subj[0]} "))
    for pos, txt in reversed(inserts):
        c = c[:pos] + txt + c[pos:]
    return c

COND_FUNCS = {'TEST_NUMVAL_C': 'TestNumvalC',  'TEST_NUMVAL': 'TestNumval', 'NUMVAL_C': 'NumvalC', 'NUMVAL': 'Numval', 'UPPER_CASE': 'Upper',
              'LOWER_CASE': 'Lower', 'TRIM': 'TrimB', 'LENGTH': 'Len'}

def convert_cond(cond):
    """COBOL condition text -> C# condition. Quoted text is hidden while the keywords are rewritten,
    so text like 'BREAD AND BUTTER', 'A=B' or 'X (Y)' is never touched."""
    lits = []

    def _mask(m):
        lits.append(m.group(0))
        return f"\x01{len(lits) - 1}\x01"

    c = re.sub(r"'[^']*'|\"[^\"]*\"", _mask, cond.strip().rstrip('.'))
    c = re.sub(r'(?<![\w-])THEN\s*$', '', c, flags=re.IGNORECASE).rstrip()   # IF cond THEN
    c = cics_names(c)
    c = expand_abbreviated(c)
    c = hyphens_to_underscores(c)
    c = re.sub(r'(?<![\w-])FUNCTION\s+MOD\s*\(\s*([^(),]+?)\s*,\s*([^(),]+?)\s*\)', r'CobolHelpers.Mod(\1, \2)', c, flags=re.IGNORECASE)
    c = re.sub(r'(?<![\w-])FUNCTION\s+(' + '|'.join(COND_FUNCS) + r')\s*\(', lambda m: f'CobolHelpers.{COND_FUNCS[m.group(1).upper()]}(', c, flags=re.IGNORECASE)
    c = rewrite_class_conditions(c)
    c = replace_figurative_constants(c)
    c = c.replace(' NOT = ', ' != ').replace(' NOT EQUAL TO ', ' != ')
    c = c.replace(' EQUAL TO ', ' == ')
    c = re.sub(r'(?<![<>!=])=(?!=)', '==', c)
    c = re.sub(r'\bAND\b', '&&', c)
    c = re.sub(r'\bOR\b', '||', c)
    def _mixed(m):
        l, op, r = m.groups()
        a, b = NUM_MAP.get(l.upper()), NUM_MAP.get(r.upper())
        if a and r.upper() in LEN_MAP:
            l = f"CobolHelpers.FmtNum({l}, {a[0]}, {a[1]})"
        elif b and l.upper() in LEN_MAP:
            r = f"CobolHelpers.FmtNum({r}, {b[0]}, {b[1]})"
        return f"{l} {op} {r}"
    c = re.sub(r'\b([A-Za-z]\w*)\s*(==|!=|NOT\s*={1,2})\s*([A-Za-z]\w*)\b', _mixed, c)
    c = rewrite_subscripts(c)
    c = re.sub(r'\b([A-Z]\w*\[[^\]]*\])\s*\(\s*(\d+)\s*:\s*(\d+)\s*\)', r'CobolHelpers.Slice(\1, \2, \3)', c)
    c = re.sub(r'\x01(\d+)\x01', lambda m: lits[int(m.group(1))], c)   # put the quoted text back
    c = normalize_strings(c)
    def _numtext(m):                    # number field vs text: compare its raw characters
        nm, op, lit = m.groups()
        nb = NUMBUF_MAP.get(nm.upper())
        if not nb or nb[5] != "D":
            return m.group(0)
        lit = lit * nb[2] if lit in (r'\0', r'\u00FF') else lit.ljust(nb[2])
        return f'REC_{nb[0]}.Get({nb[1]}, {nb[2]}) {op} "{lit}"'
    c = re.sub(r'\b([A-Za-z]\w*)\s*(==|!=)\s*"([^"]*)"', _numtext, c)
    def _textzero(m):                   # text field vs ZEROES: all '0' characters
        nm, op = m.groups()
        n = LEN_MAP.get(nm.upper())
        return f'{nm} {op} "{"0" * n}"' if n and nm.upper() not in NUMBUF_MAP else m.group(0)
    return re.sub(r'\b([A-Za-z]\w*)\s*(==|!=)\s*0(?![\w.])', _textzero, c)

LINE_SEQ_TRIM = True   # LINE SEQUENTIAL writes drop trailing spaces (GnuCOBOL default). Compilers differ.

def text_value_inits(fields):
    """C# statements that write text VALUEs (FILLER too) into the record buffers."""
    out = []
    for f in fields:
        v, pic = f['value'], f['pic']
        if v is None:
            continue
        is_text = pic is None or 'X' in pic.upper() or 'A' in pic.upper() or is_edited_pic(pic)
        if not is_text:
            if f['name'] == 'FILLER':
                if v.isdigit() and not f['usage'] and not f['in_occurs']:
                    out.append(f'REC_{f["root"].replace("-", "_")}.Set({f["offset"]}, {f["size"]}, "{v.zfill(f["size"])[-f["size"]:]}");')
                else:
                    COPY_WARNINGS.append(f"numeric VALUE {v} on a FILLER is not set yet")
            continue
        if pic is None or (f['in_occurs'] and f['name'].replace('-', '_').upper() not in TEXTOCC_MAP):
            COPY_WARNINGS.append(f"VALUE {v} on {f['name']} (group or OCCURS) is not in the buffer yet")
            continue
        all_m = re.match(r'ALL\s+', v, re.IGNORECASE)
        body = v[all_m.end():] if all_m else v
        n = f['one'] if f['name'].replace('-', '_').upper() in TEXTOCC_MAP else f['size']
        ch = FIGURATIVE.get(body.upper())
        if ch:
            expr = f"new string({ch}, {n})"
        elif body[0] in "'\"":
            inner = body[1:-1]
            if all_m and inner and '\\' not in inner:
                body = body[0] + (inner * n)[:n] + body[0]
            expr = normalize_strings(body)
        else:
            COPY_WARNINGS.append(f"VALUE {v} on {f['name']} is not understood, left blank")
            continue
        if f['name'].replace('-', '_').upper() in TEXTOCC_MAP:
            out.append(f"{f['name'].replace('-', '_')}.Fill({expr});")
        else:
            out.append(f"REC_{f['root'].replace('-', '_')}.Set({f['offset']}, {n}, {expr});")
    return out

SE_VERBS = ('ADD', 'SUBTRACT', 'MULTIPLY', 'DIVIDE', 'COMPUTE', 'STRING', 'UNSTRING')
SE_HEAD = re.compile(r'(?:NOT\s+)?(?:ON\s+)?(?:SIZE\s+ERROR|OVERFLOW)(?![\w-])', re.IGNORECASE)
SE_SPLIT = re.compile(r'(?<![\w-])((?:NOT\s+)?(?:ON\s+)?(?:SIZE\s+ERROR|OVERFLOW)|END-(?:ADD|SUBTRACT|MULTIPLY|DIVIDE|COMPUTE|STRING|UNSTRING))(?![\w-])', re.IGNORECASE)
SE_END = re.compile(r'END-(?:ADD|SUBTRACT|MULTIPLY|DIVIDE|COMPUTE|STRING|UNSTRING)\.?', re.IGNORECASE)

def mark_size_errors(lines):
    """Arithmetic with an ON SIZE ERROR clause: tag the verb line with @SE and put every clause on its own line."""
    def split_seq(ln):
        base = 7 if (len(ln) > 7 and ln[:6].strip().isdigit()) else 0
        return ln[:base], ln[base:]

    def skip(ln):
        s = split_seq(ln)[1].strip()
        return (len(ln) > 6 and ln[6] in '*/') or not s or s.startswith('*')

    out, in_proc, active = [], False, False
    for i, ln in enumerate(lines):
        pre, body = split_seq(ln)
        s = body.strip()
        if "PROCEDURE DIVISION" in s.upper():
            in_proc = True
        first = s.upper().split(None, 1)[0].rstrip('.') if s else ''
        if not in_proc or skip(ln) or not (active or first in SE_VERBS):
            out.append(ln)
            continue
        lits = []
        m = re.sub(r"'[^']*'|\"[^\"]*\"", lambda x: (lits.append(x.group(0)) or f"\x01{len(lits) - 1}\x01"), s)
        pieces = [p.strip() for p in SE_SPLIT.split(m) if p.strip()]
        if len(pieces) > 1 and pieces[-1] == '.':
            pieces[-2:] = [pieces[-2] + '.']
        tag = False
        if not active:
            nxt = next((split_seq(l)[1].strip() for l in lines[i + 1:] if not skip(l)), '')
            if any(SE_HEAD.fullmatch(p) for p in pieces) or SE_HEAD.match(nxt):
                active = tag = True
        if not active:
            out.append(ln)
            continue
        if len(pieces) == 1:
            if tag:
                lead = len(body) - len(body.lstrip())
                ln = pre + body[:lead] + '@SE ' + body[lead:]
            out.append(ln)
        else:
            for k, p in enumerate(pieces):
                out.append(' ' * 11 + ('@SE ' if tag and k == 0 else '')
                           + re.sub(r'\x01(\d+)\x01', lambda x: lits[int(x.group(1))], p))
        if m.rstrip().endswith('.') or any(SE_END.fullmatch(p) for p in pieces):
            active = False
    return out

def split_read_clauses(lines):
    """Put AT END / NOT AT END / END-READ on their own lines (only inside a READ)."""
    out, in_proc, in_read = [], False, False
    for ln in lines:
        body = ln[7:] if (len(ln) > 7 and ln[:6].strip().isdigit()) else ln
        s = body.strip()
        if "PROCEDURE DIVISION" in s.upper():
            in_proc = True
        if not in_proc or not s or s.startswith('*') or (len(ln) > 6 and ln[6] in '*/'):
            out.append(ln)
            continue
        lits = []
        m = re.sub(r"'[^']*'|\"[^\"]*\"", lambda x: (lits.append(x.group(0)) or f"\x01{len(lits) - 1}\x01"), s)
        if re.search(r'(?<![\w-])(?:READ|REWRITE)(?![\w-])', m, re.IGNORECASE):
            in_read = True
        parts = [m]
        if in_read:
            parts = re.split(r'(?<![\w-])((?:NOT\s+)?(?:AT\s+END|INVALID(?:\s+KEY)?)|END-READ|END-REWRITE)(?![\w-])', m, flags=re.IGNORECASE)
            parts = [p.strip() for p in parts if p.strip()]
        if len(parts) > 1 and parts[-1] == '.':
            parts[-2:] = [parts[-2] + '.']
        if len(parts) <= 1:
            out.append(ln)
        else:
            for p in parts:
                out.append(' ' * 11 + re.sub(r'\x01(\d+)\x01', lambda x: lits[int(x.group(1))], p))
        if m.endswith('.') or 'END-READ' in m.upper() or 'END-REWRITE' in m.upper():
            in_read = False
    return out

def build_file_map(code, fields):
    """SELECT + FD: FILE -> info, and record name -> (file, size)."""
    body = []
    for ln in code.split('\n'):
        if len(ln) > 6 and ln[6] in '*/':
            continue
        head = ln[:6].strip()
        body.append(ln[7:] if (len(ln) > 7 and (head == '' or head.isdigit())) else ln)
    text = '\n'.join(body)
    lits = []
    masked = re.sub(r"'[^'\n]*'|\"[^\"\n]*\"", lambda m: (lits.append(m.group(0)) or f"\x01{len(lits) - 1}\x01"), text)
    files, recs, cur = {}, {}, None
    sizes = {f['name']: f['size'] for f in fields if f['level'] == 1}
    for st in re.split(r'\.(?=\s|$)', masked):
        s = ' '.join(st.split()).upper()
        if "PROCEDURE DIVISION" in s:
            break
        sel = re.match(r'SELECT (?:OPTIONAL )?([A-Z0-9-]+) (.*)', s)
        if sel:
            name, rest = sel.groups()
            a = re.search(r'\bASSIGN (?:TO )?(\x01\d+\x01|[A-Z0-9-]+)', rest)
            fs = re.search(r'\bSTATUS (?:IS )?([A-Z0-9-]+)', rest)
            target = a.group(1) if a else name
            lit = lits[int(target[1:-1])][1:-1] if target.startswith('\x01') else None
            files[name] = {'lit': lit, 'target': target, 'status': fs.group(1) if fs else None,
                           'lines': ('LINE SEQUENTIAL' in rest or 'INDEXED' in rest or target in FILE_MAP) and target not in BINARY_FILES,
                           'ok': not re.search(r'\bRELATIVE\b', rest) and not (re.search(r'\bINDEXED\b', rest) and re.search(r'ACCESS (?:MODE )?(?:IS )?DYNAMIC', rest)),
                           'random': bool(re.search(r'\bINDEXED\b', rest) and re.search(r'ACCESS (?:MODE )?(?:IS )?RANDOM', rest)),
                           'keyname': (re.search(r'(?<!ALTERNATE )\bRECORD KEY (?:IS )?([A-Z0-9-]+)', rest) or [None, None])[1],
                           'altname': (re.search(r'\bALTERNATE RECORD KEY (?:IS )?([A-Z0-9-]+)', rest) or [None, None])[1]}
            continue
        fd = re.match(r'FD ([A-Z0-9-]+)', s)
        if fd:
            cur = fd.group(1)
        elif re.search(r'\b(SECTION|DIVISION)\b', s):
            cur = None
        else:
            r = re.match(r'0?1 ([A-Z0-9-]+)', s)
            if r and cur:
                if any(v[0] == cur for v in recs.values()):
                    COPY_WARNINGS.append(f"FD {cur} has several 01 records: they should share memory, but don't yet")
                recs[r.group(1)] = (cur, sizes.get(r.group(1), 0))
    mode = None                   # walk the OPEN statements: only I/O files are still unsupported
    for t in re.findall(r'[A-Z0-9-]+', masked.upper()):
        if t == 'OPEN':
            mode = '?'
        elif mode and t in ('INPUT', 'OUTPUT', 'EXTEND', 'I-O'):
            mode = t
        elif mode and t in files:
            if mode == 'I-O' and not files[t]['random']:
                files[t]['ok'] = False
        else:
            mode = None

    for fi in files.values():                       # INDEXED + ACCESS RANDOM: where the record key sits inside the record
        kf = next((f for f in fields if f['name'] == fi['keyname']), None) if fi['keyname'] else None
        fi['key'] = (kf['offset'], kf['size']) if (fi['random'] and kf) else None
        af = next((f for f in fields if f['name'] == fi['altname']), None) if fi.get('altname') else None
        fi['alt'] = (af['offset'], af['size']) if (fi['random'] and af) else None
        if fi['random'] and not fi['key']:
            fi['ok'] = False

    return files, recs

DUP_PLAN = {}      # name declared more than once -> [{'new', 'parents', 'root', 'line'}, ...] (the first declaration keeps its name)
DUP_BARE = set()   # duplicated names used without an OF qualifier
DUP_UNRES = set()  # duplicated names whose OF qualifier did not pick exactly one declaration

def disambiguate_names(code):
    """A name declared in several records: rename the later copies to NAME-DUPn so each has its own bytes."""
    global DUP_PLAN, DUP_BARE, DUP_UNRES
    DUP_PLAN, DUP_BARE, DUP_UNRES = {}, set(), set()
    lines = code.split('\n')
    occ, stack, buf, start, in_data = {}, [], "", 0, False
    for li, ln in enumerate(lines):
        if len(ln) > 6 and ln[6] in '*/':
            continue
        head = ln[:6].strip()
        body = ln[7:] if (len(ln) > 7 and (head == '' or head.isdigit())) else ln
        s = body.strip()
        if not s or s.startswith('*'):
            continue
        up = s.upper()
        if "PROCEDURE DIVISION" in up:
            break
        if "DATA DIVISION" in up:
            in_data = True
            continue
        if not in_data:
            continue
        if not buf:
            start = li
        buf = (buf + ' ' + s).strip()
        if not buf.endswith('.'):
            continue
        stmt, buf = buf, ""
        m = re.match(r'(\d{2})\s+([A-Z0-9][A-Z0-9-]*)', stmt, re.IGNORECASE)
        if not m:
            continue
        level = int(m.group(1))
        if level in (66, 88):
            continue
        if level == 77:
            level = 1
        name = m.group(2).upper()
        while stack and stack[-1][0] >= level:
            stack.pop()
        if name != 'FILLER':
            occ.setdefault(name, []).append({'line': start, 'parents': [n for _, n in reversed(stack)],
                                              'root': stack[0][1] if stack else name})
        stack.append((level, name))
    plan = {n: o for n, o in occ.items() if len(o) > 1}
    for name, olist in plan.items():
        for k, o in enumerate(olist):
            o['new'] = name
            if k == 0:
                continue
            new = f"{name}-DUP{k + 1}"
            fixed, n = re.subn(r'(?<![A-Za-z0-9-])(\d{2}\s+)' + re.escape(name) + r'(?![A-Za-z0-9-])',
                               lambda m: m.group(1) + new, lines[o['line']], count=1, flags=re.IGNORECASE)
            if n:
                lines[o['line']] = fixed
                o['new'] = new
    DUP_PLAN = plan
    return '\n'.join(lines)

def _fits(parents, quals):
    p = 0
    for q in quals:
        while p < len(parents) and parents[p] != q:
            p += 1
        if p >= len(parents):
            return False
        p += 1
    return True

def apply_qualifiers(text):
    """NAME OF RECORD for a duplicated NAME: pick the declaration that sits inside RECORD."""
    if not DUP_PLAN:
        return text
    parts = re.split(r"('[^']*'|\"[^\"]*\")", text)
    for i in range(0, len(parts), 2):
        for name, olist in DUP_PLAN.items():
            def _r(m, name=name, olist=olist):
                if not m.group(1).strip():
                    DUP_BARE.add(name)
                    return m.group(0)
                quals = [q.upper() for q in re.findall(r'\bOF\s+([A-Za-z][A-Za-z0-9-]*)', m.group(1), re.IGNORECASE)]
                hits = [o for o in olist if _fits(o['parents'], quals)]
                if len(hits) == 1:
                    return hits[0]['new']
                DUP_UNRES.add(name)
                return m.group(0)
            parts[i] = re.sub(r'(?<![A-Za-z0-9-])' + re.escape(name) + r'(?![A-Za-z0-9-])((?:\s+OF\s+[A-Za-z][A-Za-z0-9-]*)*)',
                              _r, parts[i], flags=re.IGNORECASE)
    return ''.join(parts)

def strip_ident_area(code):
    """Fixed-format columns 73-80 are an identification area the compiler ignores: cut it off."""
    out = []
    for ln in code.split('\n'):
        if len(ln) > 6 and ln[6] in '*/' and (ln[:6].strip() == '' or ln[:6].isdigit()):
            continue                    # comment line: gone before anything can mistake it for code
        if (72 < len(ln) <= 80 and ln[71] == ' ' and ' ' not in ln[72:].strip()
                and (ln[:6].strip() == '' or ln[:6].isdigit()) and ln[6:7] not in ('*', '/')):
            ln = ln[:72].rstrip()
        if ln[:6].isdigit() and not ln[6:].strip():
            ln = ''                     # a line holding only its sequence number is blank
        out.append(ln)
    return '\n'.join(out)

CICS_DECLS = {}     # C# declarations (one per BMS map) that this program's CICS statements need

def cics_opts(body):
    """The options of an EXEC CICS command: KEY(value) pairs and bare flags -> {KEY: value or None}."""
    opts, i, n = {}, 0, len(body)
    word = re.compile(r"\s*([A-Za-z][A-Za-z0-9-]*)\s*")
    while i < n:
        m = word.match(body, i)
        if not m:
            break
        key, i = m.group(1).upper(), m.end()
        if i < n and body[i] == '(':
            depth, j = 0, i
            while j < n:
                ch = body[j]
                if ch == "'":
                    j = body.find("'", j + 1)
                    if j < 0:
                        j = n
                        break
                elif ch == '(':
                    depth += 1
                elif ch == ')':
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            opts[key] = body[i + 1:j].strip()
            i = j + 1
        else:
            opts[key] = None
    return opts

def cics_map_decl(mapset, mapname, byname):
    """C# array of a BMS map's fields (screen position, attributes, symbolic-map offsets). Returns its name, or None."""
    path = None
    for d in BMS_PATHS:
        for ext in (".bms", ".BMS", ""):
            p = os.path.join(d, mapset + ext)
            if os.path.isfile(p):
                path = p
                break
        if path:
            break
    if not path:
        return None
    mp = parse_bms(path).get(mapname.upper())
    if not mp:
        return None
    cdecl = "CICS_MAP_" + re.sub(r"\W", "_", mapname.upper())

    def cs(s):
        return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'

    items = []
    for fd in mp["fields"]:
        nm, offs = fd["name"], []
        for suf in ("O", "I", "L"):
            fe = byname.get(nm + suf) if nm else None
            offs.append(str(fe["offset"]) if fe else "-1")
        items.append(f'        new CicsField({cs(nm)}, {fd["row"]}, {fd["col"]}, {fd["len"]}, {cs(",".join(fd["attrs"]))}, '
                     f'{cs(fd["color"])}, {cs(fd["initial"])}, {offs[0]}, {offs[1]}, {offs[2]})')
    CICS_DECLS[cdecl] = f"    public static CicsField[] {cdecl} = new CicsField[] {{\n" + ",\n".join(items) + "\n    };"
    return cdecl

def cics_stmt(stripped, fields):
    """One EXEC CICS statement -> C# lines, or None when it is not supported yet (the caller then leaves a visible TODO)."""
    m = re.match(r'EXEC\s+CICS\s+([A-Z]+)\b(.*?)\s*END-EXEC[\s.]*$', stripped, re.IGNORECASE | re.DOTALL)
    if not m:
        return None
    verb, o = m.group(1).upper(), cics_opts(m.group(2))
    byname = {f['name']: f for f in fields}

    def qname(arg):                                  # a COBOL name as written -> upper-case, qualifiers resolved
        return drop_qualifiers(apply_qualifiers((arg or '').strip())).strip().upper()

    def csname(arg):                                 # ... -> the C# name
        return rewrite_subscripts(hyphens_to_underscores(drop_qualifiers(apply_qualifiers((arg or '').strip()))))

    def sval(arg):                                   # an option value -> a C# string expression
        a = (arg or '').strip()
        if a[:1] in ("'", '"'):
            return '"' + a[1:-1].replace('\\', '\\\\').replace('"', '\\"') + '"'
        return f"CobolHelpers.CobolStr({csname(a)})"

    def lit(arg):                                    # a quoted literal's text, else None
        a = (arg or '').strip()
        return a[1:-1] if len(a) >= 2 and a[0] in ("'", '"') and a[-1] == a[0] else None

    def resp_lines(var):                             # store the response code (RESP2 = 0), or abend when there is no RESP
        out = []
        if o.get('RESP'):
            out.append(store_stmt(o['RESP'], f"(decimal)({var})"))
        else:
            out.append(f"if ({var} != 0) Cics.Abend({var});")
        if o.get('RESP2'):
            out.append(store_stmt(o['RESP2'], "0M"))
        return out

    if verb == 'RETURN':
        if o.get('TRANSID'):
            comm = sval(o['COMMAREA']) if o.get('COMMAREA') else "null"
            return [f"Cics.Return({sval(o['TRANSID'])}, {comm});"]
        return ["Cics.Return(null, null);"]
    if verb == 'XCTL' and o.get('PROGRAM'):
        comm = sval(o['COMMAREA']) if o.get('COMMAREA') else "null"
        return [f"Cics.Xctl({sval(o['PROGRAM'])}, {comm});"]
    if verb == 'ASSIGN':
        out = []
        for k, v in o.items():
            if k in ('APPLID', 'SYSID', 'USERID') and v:
                out.append(f'{csname(v)} = Cics.Assign("{k}");')
            else:
                return None
        return out or None
    if verb == 'SEND' and 'TEXT' in o and o.get('FROM'):
        return [f"Cics.SendText({sval(o['FROM'])}, {'true' if 'ERASE' in o else 'false'});"]
    if verb in ('SEND', 'RECEIVE') and o.get('MAP'):
        def const(arg):                              # a map name held in a field with a VALUE
            f_c = byname.get(qname(arg))
            v_c = f_c['value'] if f_c else None
            return v_c[1:-1].strip() if v_c and v_c[0] in "'\"" else None
        area_n = qname(o.get('FROM') if verb == 'SEND' else o.get('INTO'))
        mapname = lit(o['MAP']) or const(o['MAP']) or area_n[:-1]
        mapset = lit(o.get('MAPSET')) or const(o.get('MAPSET')) or find_mapset(mapname)
        if not mapname or not mapset:
            return None
        area = (o.get('FROM') if verb == 'SEND' else o.get('INTO')) or (mapname + ('O' if verb == 'SEND' else 'I'))
        fa = byname.get(qname(area))
        cdecl = cics_map_decl(mapset, mapname, byname) if fa else None
        if not cdecl:
            return None
        rec = "REC_" + fa['root'].replace('-', '_') # type: ignore
        if verb == 'SEND':
            return [f"Cics.SendMap({rec}, {cdecl}, {'true' if 'ERASE' in o else 'false'});"]
        return ["{", f"int _rc = Cics.ReceiveMap({rec}, {cdecl});"] + resp_lines("_rc") + ["}"]
    ds = o.get('DATASET') or o.get('FILE')
    if verb == 'READ' and ds and o.get('INTO') and o.get('RIDFLD'):
        into = csname(o['INTO'])
        if re.sub(r'\[.*$', '', into).upper() not in LEN_MAP:
            return None
        hold = [f"if (_rd != null) Cics.Hold({sval(ds)}, _rd);"] if 'UPDATE' in o else []
        return (["{", f"string _rd = Cics.Read({sval(ds)}, {sval(o['RIDFLD'])}, out int _rs);",
                 f"if (_rd != null) {into} = _rd;"] + hold + resp_lines("_rs") + ["}"])
    if verb == 'REWRITE' and ds and o.get('FROM'):
        return ["{", f"Cics.Rewrite({sval(ds)}, {sval(o['FROM'])}, out int _rs);"] + resp_lines("_rs") + ["}"]
    if verb == 'SYNCPOINT':
        return [f"Cics.Syncpoint({'true' if 'ROLLBACK' in o else 'false'});"]

def translate_cobol_to_csharp(cobol_code, src_dir=None, prog="MAIN", units=None):
    global PROP_MAP, INIT_MAP, NUM_MAP, LEN_MAP, EDIT_MAP, NUMBUF_MAP, OCCNUM_MAP, TEXTOCC_MAP
    TYPE_MAP.clear(); COND88.clear()      # nothing leaks from one program into the next
    cobol_code = expand_copybooks(cobol_code, src_dir)
    cobol_code = strip_ident_area(cobol_code)
    cobol_code = convert_hex_literals(cobol_code)
    cobol_code = disambiguate_names(cobol_code)
    lines = cobol_code.split('\n')
    # --- join continuation lines: in the PROCEDURE DIVISION, any line that doesn't start with a
    #     COBOL verb (and isn't a paragraph header) continues the previous statement ---
    STMT_STARTERS = {
        "IF", "ELSE", "EVALUATE", "WHEN", "PERFORM", "DISPLAY", "COMPUTE", "MOVE", "ADD",
        "SUBTRACT", "MULTIPLY", "DIVIDE", "STOP", "GOBACK", "EXIT", "CONTINUE", "INITIALIZE",
        "READ", "WRITE", "REWRITE", "DELETE", "START", "OPEN", "CLOSE", "CALL", "ACCEPT",
        "STRING", "UNSTRING", "INSPECT", "SET", "GO", "SEARCH", "SORT", "NEXT", "AT", "NOT",
        "ON", "INVALID", "ALTER", "ENTRY", "CANCEL", "RETURN", "RELEASE", "MERGE",
    }
    merged = []
    in_proc = False
    last_idx = None   # index in merged of the last real (non-comment, non-blank) line
    in_exec = False   # True while inside an EXEC ... END-EXEC block
    in_data = False   # True inside the DATA DIVISION
    for ln in lines:
        body = ln[7:] if (len(ln) > 7 and ln[:6].strip().isdigit()) else ln
        s = body.strip()
        up = s.upper()
        if "PROCEDURE DIVISION" in up:
            in_proc = True
        is_blank_or_comment = (not s) or s.startswith('*')
        if "DATA DIVISION" in up:
            in_data = True
        if "PROCEDURE DIVISION" in up:
            in_data = False
        if (in_data and last_idx is not None and not is_blank_or_comment
                and (not re.match(r'\d{1,2}(\s|$)', s) or re.search(r'(?:(?<![\w-])(?:VALUES?|ARE|IS|THRU|THROUGH)|,)\s*$', merged[last_idx], re.IGNORECASE))
                and not re.match(r'(FD|SD)\s', up)
                and "DATA DIVISION" not in up and not up.endswith(" SECTION.")
                and not merged[last_idx].rstrip().endswith('.')):
            merged[last_idx] = merged[last_idx].rstrip() + ' ' + s      # a declaration that continues on the next line (VALUE on its own line, ...)
            continue
        is_area_a = len(ln) > 7 and ln[7] != ' '          # paragraph headers start in Area A
        first = up.split(None, 1)[0].rstrip('.') if up else ''
        starts_stmt = first in STMT_STARTERS or first.startswith('END-') or first == 'EXEC'
        if in_exec and last_idx is not None and not is_blank_or_comment:
            # inside EXEC ... END-EXEC every line belongs to the one EXEC statement
            merged[last_idx] = merged[last_idx].rstrip() + ' ' + s
            if 'END-EXEC' in up:
                in_exec = False
            continue
        if in_proc and first == 'EXEC' and 'END-EXEC' not in up:
            in_exec = True
        if (in_proc and last_idx is not None and not is_blank_or_comment and not is_area_a
                and not starts_stmt and "PROCEDURE DIVISION" not in up):
            merged[last_idx] = merged[last_idx].rstrip() + ' ' + s
        else:
            merged.append(ln)
            if not is_blank_or_comment:
                last_idx = len(merged) - 1
    lines = merged
    lines = split_read_clauses(lines)
    lines = split_search_clauses(lines)
    lines = mark_size_errors(lines)
    layout_fields = compute_layout(cobol_code)
    for f in layout_fields:
        if f['name'] == 'DFHCOMMAREA' and f['level'] == 1:
            f['size'] = max(f['size'], 32767)
    prop_map = PROP_MAP = build_prop_map(layout_fields)
    OCCNUM_MAP = build_occnum_map(layout_fields)
    TEXTOCC_MAP = build_textocc_map(layout_fields)
    idx_set = {n.replace('-', '_').upper() for f in layout_fields for n in f.get('indexed', [])}
    INIT_MAP = build_init_map(layout_fields)
    NUM_MAP = build_num_map(layout_fields)
    LEN_MAP = build_len_map(layout_fields)
    JUST_MAP.clear(); JUST_MAP.update({f['name'].replace('-', '_'): f['size'] for f in layout_fields if f['just'] and not f['in_occurs']})
    EDIT_MAP = build_edit_map(layout_fields)
    NUMBUF_MAP = build_numbuf_map(layout_fields)
    CICS_DECLS.clear()
    TYPE_MAP.setdefault('RETURN_CODE', 'int')      # the RETURN-CODE special register: stores into it are cast to int

    csharp_vars = []
    files, file_recs = build_file_map(cobol_code, layout_fields)
    for fname, fi in files.items():
        if fi['ok']:
            csharp_vars.append(f"        public static CobolFile F_{fname.replace('-', '_')} = new CobolFile("
                               f"{str(fi['lines']).lower()}, {str(LINE_SEQ_TRIM).lower()}"
                               + (f", {fi['key'][0]}, {fi['key'][1]}" if fi.get('key') else "") + (f", {fi['alt'][0]}, {fi['alt'][1]}" if fi.get('alt') else "") + ");")

    def file_call(fname, call):
        status = files[fname]['status']
        if not status:
            return f"CobolFile.Must({call});"
        v = status.replace('-', '_')
        info = NUM_MAP.get(v)
        return f"{v} = ({info[2]})CobolHelpers.ParseNum({call});" if info else f"{v} = {call};"
    init_stmts = []
    paragraphs = []
    current_para = None
    current_section = None
    declared_names = set()
    referenced_names = set()
    para_names = set()

    # 🆕 Track which group names have OCCURS so we can mark children
    occurs_groups = {}  # level -> name (a stack of "in this OCCURS group")
    last_data_name = None  # most recent non-88 variable, used as the parent of 88-levels
    eval_stack = []        # open EVALUATE statements (they can nest)
    read_stack = []
    se_stack = []
    search_stack = []
    ns_labels = []
    proc_using = None
    loop_counter = [0]     # numbers generated for-loops so nested ones get distinct names
    pending_period = False   # the previous statement ended with a period: it must close every open IF/loop/EVALUATE

    RESERVED_STATEMENTS = {
        "EXIT", "CONTINUE", "GOBACK", "STOP",
        "END-IF", "END-PERFORM", "END-EVALUATE", "END-READ",
        "END-WRITE", "END-REWRITE", "END-DELETE", "END-START",
        "END-CALL", "END-COMPUTE", "END-ADD", "END-SUBTRACT",
        "END-MULTIPLY", "END-DIVIDE", "END-DISPLAY",
    }

    for line in lines:
        original = line
        if len(line) > 7 and line[:6].strip().isdigit():
            clean_line = line[7:]
        else:
            clean_line = line
        clean_line = clean_line.rstrip()
        stripped = clean_line.strip()

        if not stripped or stripped.startswith('*'):
            continue

        size_err = False
        if stripped.startswith('@SE '):
            size_err, stripped = True, stripped[4:]
        stripped = re.sub(r'(?:\s*\.)+$', '.', stripped)

        if current_section == "PROCEDURE" and not stripped.upper().startswith("EXEC"):
            stripped = drop_qualifiers(apply_qualifiers(stripped))
            def _lenof(m):
                f_l = next((f for f in layout_fields if f['name'] == m.group(1).upper()), None)
                return str(f_l['one']) if f_l else m.group(0)
            stripped = re.sub(r'(?<![\w-])LENGTH\s+OF\s+([A-Z][A-Z0-9-]*)(?![\w-])', _lenof, stripped, flags=re.IGNORECASE)
            stripped = re.sub(r'([A-Za-z0-9])\s*\(([^()\'"]*:[^()\'"]*)\)',
            lambda m: m.group(1) + '(' + re.sub(r'\s*([+:])\s*', r'\1', m.group(2).strip()) + ')', stripped)

        upper = stripped.upper()

        if "IDENTIFICATION DIVISION" in upper:
            current_section = "ID"; continue
        if "ENVIRONMENT DIVISION" in upper:
            current_section = "ENV"; continue
        if "DATA DIVISION" in upper:
            current_section = "DATA"; continue
        if "PROCEDURE DIVISION" in upper:
            current_section = "PROCEDURE"
            m_us = re.search(r'PROCEDURE\s+DIVISION\s+USING\s+([A-Z0-9-]+)', upper)
            if m_us:
                proc_using = m_us.group(1).replace('-', '_')
            continue
        if upper.startswith("PROGRAM-ID"): continue
        if upper.startswith("AUTHOR"): continue
        if upper.startswith("SELECT "): continue
        if upper.startswith("FILE-CONTROL"): continue
        if upper.startswith("INPUT-OUTPUT SECTION"): continue
        if upper.startswith("FILE SECTION"): continue
        if upper.startswith("WORKING-STORAGE SECTION"):
            current_section = "DATA"; continue
        if upper.startswith("FD "): continue
        if upper.startswith("COPY "): continue
        if upper.startswith("RECORDING MODE"): continue
        if upper.startswith("RECORD IS"): continue
        if upper.startswith("FROM ") and "DEPENDING" not in upper: continue
        if upper.startswith("ON ") and not upper.startswith("ON SIZE") and not upper.startswith("ON OVERFLOW"): continue
        if upper.startswith("ORGANIZATION"): continue
        if upper.startswith("ACCESS MODE"): continue
        if upper.startswith("RECORD KEY"): continue
        if upper.startswith("FILE STATUS"): continue
        if upper.startswith("ASSIGN"): continue

        # --- DATA DIVISION ---
        if current_section == "DATA":
            m88 = re.match(r'88\s+([A-Z0-9-]+)\s+VALUES?\s+(?:ARE\s+)?(.+?)\.?$', stripped, re.IGNORECASE)
            if m88:
                cs_name = m88.group(1).replace('-', '_')
                if cs_name not in declared_names:
                    declared_names.add(cs_name)
                    lit88 = r"'[^']*'|\"[^\"]*\"|-?\d+(?:\.\d+)?|(?<![\w-])(?:SPACES?|LOW-VALUES?|HIGH-VALUES?|ZERO(?:E?S)?)(?![\w-])"
                    def _v(v):
                        return normalize_strings(v if v[0] in "'\"-0123456789" else replace_figurative_constants(v))
                    pairs = [(_v(a), _v(b) if b else None) for a, b in re.findall(
                        rf"({lit88})(?:\s+(?:THRU|THROUGH)\s+({lit88}))?", m88.group(2), re.IGNORECASE)]
                    if last_data_name and pairs:
                        def _t(a, b):
                            if b is None:
                                return f"{last_data_name} == {a}"
                            if a.startswith('"'):
                                return f"(CobolHelpers.Cmp({last_data_name}, {a}) >= 0 && CobolHelpers.Cmp({last_data_name}, {b}) <= 0)"
                            return f"({last_data_name} >= {a} && {last_data_name} <= {b})"
                        tests = pad_text_compares(" || ".join(_t(a, b) for a, b in pairs))
                        COND88[cs_name.upper()] = (last_data_name, add_decimal_suffix(pairs[0][0]))
                        csharp_vars.append(f"        public static bool {cs_name} => ({tests});")
                    else:
                        csharp_vars.append(f"        public static bool {cs_name} = false;  // TODO: 88-level with no parent")
                continue

            # --- level/name head: runs for EVERY declaration line (group or elementary) ---
            m_head = re.match(r'(\d{2})\s+([A-Z0-9][A-Z0-9-]*)', stripped, re.IGNORECASE)
            if not m_head:
                continue

            level_int = int(m_head.group(1))
            if level_int == 77:
                level_int = 1          # a 77 is standalone: it closes any open group / OCCURS table
            head_name = m_head.group(2).replace('-', '_')
            last_data_name = head_name

            # leaving an OCCURS group? pop it (same or shallower level ends the group)
            while occurs_groups and list(occurs_groups.keys())[-1] >= level_int:
                occurs_groups.popitem()

            # entering one? push (name, count)
            occurs_match = re.search(r'OCCURS\s+(\d+)', stripped, re.IGNORECASE)
            if occurs_match:
                occurs_groups[level_int] = (head_name, int(occurs_match.group(1)))

            # strip the OCCURS clause so the big regex below can still match PIC lines
            decl = re.sub(r'\s+OCCURS\s+\d+(\s+TIMES)?', '', stripped, flags=re.IGNORECASE)
            decl = re.sub(r'\s+INDEXED\s+BY\s+[A-Z0-9,\s-]*?(?=\.?\s*$)', '', decl, flags=re.IGNORECASE)

            m = re.match(
                r'(\d{2})\s+([A-Z0-9][A-Z0-9-]*)\s+'
                r'(?:(?:REDEFINES\s+[A-Z0-9-]+\s+)?PIC\s+(' + PIC_CHARS + r'))?'
                r'(?:\s+(?:USAGE\s+(?:IS\s+)?)?(COMP-[0-9]|COMPUTATIONAL(?:-[0-9])?|COMP|BINARY|PACKED-DECIMAL|DISPLAY))?'
                r'(?:\s+VALUE\s+(.+?))?\.?$',
                decl, re.IGNORECASE
            )
            if m:
                level, name, pic, usage, value = m.groups()
                cs_name = name.replace('-', '_')
                if cs_name.upper() == 'FILLER':
                    continue

                if cs_name not in declared_names:
                    declared_names.add(cs_name)
                    if pic is not None:
                        cs_type = map_pic_to_csharp(pic)
                        init = ""
                        if value:
                            v = value.strip().rstrip('.')
                            fig = FIGURATIVE.get(re.sub(r'^ALL\s+', '', v, flags=re.IGNORECASE).upper())
                            if fig and cs_type == "string":
                                init = f" = new string({fig}, {pic_bytes(pic, usage)})"
                            elif fig == "'0'" and cs_type in ("int", "long", "decimal"):
                                init = " = 0"
                            elif cs_type == "string":
                                init = f" = {normalize_strings(v)}"
                            elif cs_type in ("int", "long"):
                                init = f" = {v}"
                            elif cs_type == "decimal":
                                init = f" = {add_decimal_suffix(v)}"

                        if cs_name.upper() in OCCNUM_MAP:         # numeric table element: real bytes inside the record buffer
                            o_rec, o_off, o_str, o_cnt, o_len, o_dec, o_sg, o_kind = OCCNUM_MAP[cs_name.upper()][:8]
                            csharp_vars.append(f'        public static NumArray {cs_name} = new NumArray(REC_{o_rec}, {o_off}, {o_str}, {o_cnt}, {o_len}, {o_dec}, {"true" if o_sg else "false"}, "{o_kind}");')
                            vv = (value or '').strip().rstrip('.')
                            vfig = FIGURATIVE.get(re.sub(r'^ALL\s+', '', vv, flags=re.IGNORECASE).upper())
                            if not vv or vfig == "'0'":
                                init_stmts.append(f"{cs_name}.Clear();")
                            elif re.fullmatch(r'[+-]?\d+(\.\d+)?', vv):
                                init_stmts.append(f"{cs_name}.Fill({add_decimal_suffix(vv.lstrip('+'))});")
                            else:
                                init_stmts.append(f"{cs_name}.Clear();")
                                init_stmts.append(f"// TODO: VALUE {vv} for {cs_name}")
                        elif cs_name.upper() in TEXTOCC_MAP:         # text table element: real bytes inside the record buffer
                            t_rec, t_off, t_str, t_cnt, t_len = TEXTOCC_MAP[cs_name.upper()]
                            csharp_vars.append(f'        public static TextArray {cs_name} = new TextArray(REC_{t_rec}, {t_off}, {t_str}, {t_cnt}, {t_len});')
                        elif occurs_groups:   # inside an OCCURS item -> array
                            n = list(occurs_groups.values())[-1][1]
                            csharp_vars.append(f"        public static {cs_type}[] {cs_name} = new {cs_type}[{n}];")
                        elif cs_name.upper() in NUMBUF_MAP:       # COMP / COMP-3: real bytes inside the record buffer
                            rec_n, off_n, sz_n, dec_n, sg_n, kind_n, ct_n = NUMBUF_MAP[cs_name.upper()]
                            cast_n = f"({ct_n})" if ct_n in ("int", "long") else ""
                            sg_s = "true" if sg_n else "false"
                            args_n = f'{off_n}, {sz_n}, {dec_n}, {sg_s}, "{kind_n}"'
                            csharp_vars.append(f"        public static {ct_n} {cs_name} {{ get => {cast_n}REC_{rec_n}.GetNum({args_n}); set => REC_{rec_n}.SetNum({args_n}, value); }}")
                            if value:
                                vv = value.strip().rstrip('.')
                                vfig = FIGURATIVE.get(re.sub(r'^ALL\s+', '', vv, flags=re.IGNORECASE).upper())
                                if vfig == "'0'":
                                    init_stmts.append(f"{cs_name} = 0;")
                                elif re.fullmatch(r'[+-]?\d+(\.\d+)?', vv):
                                    init_stmts.append(f"{cs_name} = {add_decimal_suffix(vv.lstrip('+'))};")
                                else:
                                    init_stmts.append(f"// TODO: VALUE {vv} for {cs_name}")
                            else:
                                init_stmts.append(f"{cs_name} = 0;")
                        elif cs_type == "string" and cs_name.upper() in prop_map:
                            rec, off, ln = prop_map[cs_name.upper()]
                            csharp_vars.append(
                                f"        public static string {cs_name} {{ get => REC_{rec}.Get({off}, {ln}); set => REC_{rec}.Set({off}, {ln}, value); }}")
                        else:
                            csharp_vars.append(f"        public static {cs_type} {cs_name}{init};")
            elif head_name.upper() in prop_map and head_name not in declared_names:
                rec, off, ln = prop_map[head_name.upper()]
                declared_names.add(head_name)
                csharp_vars.append(
                    f"        public static string {head_name} {{ get => REC_{rec}.Get({off}, {ln}); set => REC_{rec}.Set({off}, {ln}, value); }}")
            continue

        # --- PROCEDURE DIVISION ---
        if current_section == "PROCEDURE":
            if pending_period and current_para is not None:      # flush the previous sentence's closing braces
                for _ in range(max(0, open_braces(current_para["body"]))):
                    current_para["body"].append("            }")
                eval_stack.clear()
                for k_ns in ns_labels:
                    current_para["body"].append(f"            _ns{k_ns}: ;")
                ns_labels.clear()
                read_stack.clear()
                se_stack.clear()
                for s_open in search_stack:
                    finish_search(s_open)
                search_stack.clear()
            pending_period = stripped.rstrip().endswith('.')
            is_area_a = (len(original) > 7 and original[7] != ' ')
            if is_area_a:
                m_para = re.match(r'^([A-Z0-9][A-Z0-9-]*)\.\s*$', stripped)
                if m_para and m_para.group(1).upper() not in RESERVED_STATEMENTS:
                    para_name = fix_para_name(m_para.group(1))
                    if para_name in para_names:
                        continue
                    para_names.add(para_name)
                    current_para = {"name": para_name, "body": []}
                    paragraphs.append(current_para)
                    continue

            if current_para is None:
                current_para = {"name": "MAIN", "body": []}
                paragraphs.append(current_para)
                para_names.add("MAIN")

            def emit(s):
                current_para["body"].append(s) # type: ignore

            def collect_names(text):
                text = re.sub(r"'[^']*'|\"[^\"]*\"", " ", text)    # ignore text inside quotes
                for tok in re.findall(r'[A-Z][A-Z0-9_-]*', text):
                    referenced_names.add(tok.replace('-', '_'))

            if stripped.startswith("IF "):
                cond = convert_cond(stripped[3:].strip())
                collect_names(stripped)
                emit(f"            if ({cond}) {{")
                continue

            if stripped == "ELSE":
                emit("            } else {")
                continue

            if stripped.rstrip('.') == "END-IF":
                emit("            }")
                continue

            # --- SEARCH / SEARCH ALL ... AT END ... WHEN ... END-SEARCH ---
            m_srch = re.match(r'SEARCH\s+(ALL\s+)?([A-Z0-9-]+)(?:\s+VARYING\s+(\S+?))?\.?$', stripped, re.IGNORECASE)
            if m_srch:
                s_all, s_tab = bool(m_srch.group(1)), m_srch.group(2).upper()
                s_var = hyphens_to_underscores(m_srch.group(3)) if m_srch.group(3) else None
                tbl = next((f for f in layout_fields if f['name'] == s_tab and f['occurs'] > 1), None)
                ixs = [x.replace('-', '_') for x in tbl['indexed']] if tbl else []
                s_idx, s_extra = (ixs[0] if ixs else None), None
                s_ok = bool(tbl and ixs and not tbl['depending'] and not (s_var and '(' in s_var))
                if s_ok and s_var:
                    if s_var.upper() in [x.upper() for x in ixs]:
                        s_idx = next(x for x in ixs if x.upper() == s_var.upper())
                    elif s_var.upper() in NUM_MAP:
                        s_extra = store_stmt(s_var, f"(decimal)({s_var}) + 1")
                    elif s_var.upper() in idx_set:
                        s_extra = f"{s_var}++;"
                    else:
                        s_ok = False
                loop_counter[0] += 1
                srch = {'k': loop_counter[0], 'ok': s_ok, 'all': s_all, 'idx': s_idx, 'extra': s_extra,
                        'n': tbl['occurs'] if tbl is not None and s_ok else 0, 'conds': [], 'open': False,
                        'rd': len(read_stack), 'ev': len(eval_stack), 'para': current_para} # type: ignore
                if s_ok:
                    if s_all:
                        s_msg = "SEARCH ALL is done as a scan from the first element: same answer as the binary search on a sorted table, but unsorted tables or duplicate keys can differ"
                        if s_msg not in COPY_WARNINGS:
                            COPY_WARNINGS.append(s_msg)
                    emit("            {")
                    emit(f"            //@SEARCH {srch['k']}")
                else:
                    emit(f"            // TODO: {stripped}")
                search_stack.append(srch)
                continue

            if (re.match(r'AT\s+END\.?$', stripped, re.IGNORECASE) and search_stack
                    and len(read_stack) == search_stack[-1]['rd']):
                srch = search_stack[-1]
                emit(f"            if (_w{srch['k']} == 0) {{" if srch['ok'] else "            if (false) {")
                srch['open'] = True
                continue

            m_swh = re.match(r'WHEN\s+(.+?)\.?$', stripped, re.IGNORECASE)
            if m_swh and search_stack and len(eval_stack) == search_stack[-1]['ev']:
                srch = search_stack[-1]
                w_text = m_swh.group(1).strip()
                if srch['ok']:
                    srch['conds'].append(convert_cond(w_text))
                    collect_names(w_text)
                    w_test = f"_w{srch['k']} == {len(srch['conds'])}"
                else:
                    w_test = "false"
                emit(("            } else if (" if srch['open'] else "            if (") + w_test + ") {")
                srch['open'] = True
                continue

            if stripped.rstrip('.').upper() == "END-SEARCH":
                if search_stack:
                    srch = search_stack.pop()
                    if srch['open']:
                        emit("            }")
                    if srch['ok']:
                        emit("            }")
                        finish_search(srch)
                continue

            m_eval = re.match(r'EVALUATE\s+(.+?)\.?$', stripped, re.IGNORECASE)
            if m_eval:
                subj = m_eval.group(1).strip()
                eval_stack.append({'subj': None if subj.upper() == 'TRUE' else subj,
                                   'n': 0, 'hdr_idx': None})
                continue

            m_when = re.match(r'WHEN\s+(.+?)\.?$', stripped, re.IGNORECASE)
            if m_when:
                if not eval_stack:
                    continue
                ev = eval_stack[-1]
                text = m_when.group(1).strip()
                if text.upper() == 'OTHER':
                    emit("            } else {" if ev['n'] > 0 else "            if (true) {")
                    ev['n'] += 1
                    ev['hdr_idx'] = None
                    continue
                cond = convert_cond(text if ev['subj'] is None else f"{ev['subj']} = {text}")
                body = current_para["body"]
                if ev['hdr_idx'] is not None and ev['hdr_idx'] == len(body) - 1:
                    # stacked WHENs share one body: OR this condition into the previous header
                    body[ev['hdr_idx']] = body[ev['hdr_idx']][:-3] + f" || ({cond})) {{"
                else:
                    emit(f"            if ({cond}) {{" if ev['n'] == 0 else f"            }} else if ({cond}) {{")
                    ev['n'] += 1
                    ev['hdr_idx'] = len(body) - 1
                continue

            if stripped.rstrip('.').upper() == "END-EVALUATE":
                if eval_stack:
                    ev = eval_stack.pop()
                    if ev['n'] > 0:
                        emit("            }")
                continue

            # --- PERFORM n TIMES  (inline, closed by END-PERFORM) ---
            m_times1 = re.match(r'PERFORM\s+([A-Z0-9][A-Z0-9-]*)\s+TIMES\.?$', stripped, re.IGNORECASE)
            if m_times1:
                loop_counter[0] += 1
                k = loop_counter[0]
                n = hyphens_to_underscores(m_times1.group(1))
                emit(f"            for (int _t{k} = 0; _t{k} < (int)({n}); _t{k}++) {{")
                continue

            # --- PERFORM para [THRU para2] n TIMES | UNTIL cond | VARYING v FROM a BY b UNTIL cond ---
            m_pl = re.match(
                r'PERFORM\s+(?!UNTIL\b|VARYING\b)([A-Z0-9][A-Z0-9-]*)(?:\s+THRU\s+([A-Z0-9][A-Z0-9-]*))?\s+'
                r'(?:(\S+)\s+TIMES|UNTIL\s+(.+?)|VARYING\s+([A-Z0-9][A-Z0-9-]*)\s+FROM\s+(.+?)\s+BY\s+(.+?)\s+UNTIL\s+(.+?))\.?$',
                stripped, re.IGNORECASE)
            if m_pl:
                p1 = fix_para_name(m_pl.group(1))
                p2 = fix_para_name(m_pl.group(2)) if m_pl.group(2) else None
                call = f"//@THRU {p1} {p2}" if p2 else f"{p1}();"
                loop_counter[0] += 1
                k = loop_counter[0]
                if m_pl.group(3):
                    n = hyphens_to_underscores(m_pl.group(3))
                    head = f"for (int _t{k} = 0; _t{k} < (int)({n}); _t{k}++) {{"
                elif m_pl.group(4):
                    head = f"while (!({convert_cond(m_pl.group(4))})) {{"
                else:
                    v = hyphens_to_underscores(m_pl.group(5))
                    f0 = hyphens_to_underscores(m_pl.group(6))
                    by = hyphens_to_underscores(m_pl.group(7))
                    head = f"for ({v} = {f0}; !({convert_cond(m_pl.group(8))}); {v} += {by}) {{"
                emit("            " + head)
                emit("            " + call)
                emit("            }")
                continue
            m_perf = re.match(
                r'PERFORM\s+([A-Z0-9-]+)(?:\s+THRU\s+([A-Z0-9-]+))?\.?$',
                stripped, re.IGNORECASE)
            if m_perf:
                p1 = fix_para_name(m_perf.group(1))
                p2 = m_perf.group(2)
                if p2:
                    emit(f"            //@THRU {p1} {fix_para_name(p2)}")
                else:
                    emit(f"            {p1}();")
                continue

            m_until = re.match(r'PERFORM\s+UNTIL\s+(.+)', stripped, re.IGNORECASE)
            if m_until:
                cond = f"!({convert_cond(m_until.group(1).strip())})"
                collect_names(stripped)
                emit(f"            while ({cond}) {{")
                continue

            m_perf_var = re.match(
                r'PERFORM\s+VARYING\s+([A-Z0-9-]+)\s+FROM\s+(.+?)\s+BY\s+(.+?)\s+UNTIL\s+(.+)',
                stripped, re.IGNORECASE)
            if m_perf_var:
                var, start, step, cond = m_perf_var.groups()
                v = hyphens_to_underscores(var)
                f0 = hyphens_to_underscores(start)
                by = hyphens_to_underscores(step)
                emit(f"            for ({v} = {f0}; !({convert_cond(cond)}); {v} += {by}) {{")
                continue

            if stripped.rstrip('.') == "END-PERFORM":
                emit("            }")
                continue

            if stripped.startswith("DISPLAY "):
                content = stripped[len("DISPLAY "):].strip().rstrip('.')
                expr = build_display_expr(content)
                if expr:
                    emit(f"            Console.WriteLine({expr});")
                else:
                    emit(f"            // TODO: {stripped}")
                continue

            # --- ROUNDED / ON SIZE ERROR on ADD, SUBTRACT, MULTIPLY, DIVIDE, COMPUTE ---
            m_endar = re.match(r'END-(ADD|SUBTRACT|MULTIPLY|DIVIDE|COMPUTE|STRING|UNSTRING)\.?$', stripped, re.IGNORECASE)
            if m_endar and se_stack and se_stack[-1]['verb'] == m_endar.group(1).upper():
                se = se_stack.pop()
                if se['open']:
                    emit("            }")
                if se['block']:
                    emit("            }")
                continue

            m_se = re.match(r'(NOT\s+)?(?:ON\s+)?(?:SIZE\s+ERROR|OVERFLOW)\.?$', stripped, re.IGNORECASE)
            if m_se:
                if not se_stack:
                    emit(f"            // TODO (SIZE ERROR clause without its statement): {stripped}")
                    continue
                se = se_stack[-1]
                if se['open']:
                    emit("            }")
                test = "false" if se['f'] is None else ("!" + se['f'] if m_se.group(1) else se['f'])
                emit(f"            if ({test}) {{")
                se['open'] = True
                continue

            if ((size_err or re.search(r'(?<![A-Z0-9-])ROUNDED(?![A-Z0-9-])', stripped, re.IGNORECASE))
                    and re.match(r'(?:ADD|SUBTRACT|MULTIPLY|DIVIDE|COMPUTE)\s', stripped, re.IGNORECASE)):
                verb = stripped.split()[0].upper()
                txt = stripped.rstrip().rstrip('.').strip()
                su = txt.upper()

                def _op(x):
                    x = hyphens_to_underscores(x.strip().strip(',').rstrip('.'))
                    return add_decimal_suffix(rewrite_subscripts(replace_figurative_constants(x)))

                def _tg(text):                      # "A ROUNDED B" -> [[A, True], [B, False]]
                    res = []
                    for tk in text.replace(',', ' ').split():
                        if tk.upper() == 'ROUNDED' and res:
                            res[-1][1] = True
                        else:
                            res.append([tk, False])
                    return res

                def _sm(items):
                    return "(decimal)(" + items[0] + ")" + "".join(f" + ({i})" for i in items[1:])

                def _tinfo(t):
                    tg = rewrite_subscripts(hyphens_to_underscores(t.strip().rstrip('.')))
                    inf = NUM_MAP.get(tg.upper())
                    ct = TYPE_MAP.get(re.sub(r'\[.*$', '', tg).upper())
                    return inf, (inf[1] if inf else (0 if ct in ('int', 'long') else None))

                stores = None                       # list of (target, rounded, C# value)
                if '**' not in txt and not re.search(r'(?<![A-Z0-9-])REMAINDER(?![A-Z0-9-])|ROUNDED\s+MODE', su):
                    if verb == 'COMPUTE':
                        mc = re.match(r'COMPUTE\s+([A-Z0-9-]+(?:\([^()]*\))?)(\s+ROUNDED)?\s*=\s*(.+)$', txt, re.IGNORECASE)
                        if mc:
                            ex = decimalize(rewrite_subscripts(replace_figurative_constants(hyphens_to_underscores(mc.group(3)))))
                            stores = [(mc.group(1), bool(mc.group(2)), ex)]
                    elif verb == 'ADD':
                        ma = re.match(r'ADD\s+(.+?)\s+TO\s+(.+?)(?:\s+GIVING\s+(.+))?$', txt, re.IGNORECASE)
                        if ma:
                            ops = [_op(tk) for tk in ma.group(1).replace(',', ' ').split()]
                            if ma.group(3):
                                more = [_op(tk) for tk in ma.group(2).replace(',', ' ').split() if tk.upper() != 'ROUNDED']
                                stores = [(t, r, _sm(ops + more)) for t, r in _tg(ma.group(3))]
                            else:
                                stores = [(t, r, f"(decimal)({_op(t)}) + ({_sm(ops)})") for t, r in _tg(ma.group(2))]
                    elif verb == 'SUBTRACT':
                        ms = re.match(r'SUBTRACT\s+(.+?)\s+FROM\s+(.+?)(?:\s+GIVING\s+(.+))?$', txt, re.IGNORECASE)
                        if ms:
                            ops = [_op(tk) for tk in ms.group(1).replace(',', ' ').split()]
                            if ms.group(3):
                                stores = [(t, r, f"(decimal)({_op(ms.group(2))}) - ({_sm(ops)})") for t, r in _tg(ms.group(3))]
                            else:
                                stores = [(t, r, f"(decimal)({_op(t)}) - ({_sm(ops)})") for t, r in _tg(ms.group(2))]
                    elif verb == 'MULTIPLY':
                        mm2 = re.match(r'MULTIPLY\s+(.+?)\s+BY\s+(.+?)(?:\s+GIVING\s+(.+))?$', txt, re.IGNORECASE)
                        if mm2:
                            fa = _op(mm2.group(1))
                            if mm2.group(3):
                                stores = [(t, r, f"(decimal)({fa}) * ({_op(mm2.group(2))})") for t, r in _tg(mm2.group(3))]
                            else:
                                stores = [(t, r, f"(decimal)({_op(t)}) * ({fa})") for t, r in _tg(mm2.group(2))]
                    elif verb == 'DIVIDE':
                        md = re.match(r'DIVIDE\s+(.+?)\s+(INTO|BY)\s+(.+?)(?:\s+GIVING\s+(.+))?$', txt, re.IGNORECASE)
                        if md and (md.group(2).upper() == 'INTO' or md.group(4)):
                            da, dkw, db, dg = md.groups()
                            if dkw.upper() == 'INTO' and dg:
                                stores = [(t, r, f"(decimal)({_op(db)}) / ({_op(da)})") for t, r in _tg(dg)]
                            elif dkw.upper() == 'INTO':
                                stores = [(t, r, f"(decimal)({_op(t)}) / ({_op(da)})") for t, r in _tg(db)]
                            else:
                                stores = [(t, r, f"(decimal)({_op(da)}) / ({_op(db)})") for t, r in _tg(dg)]

                ok = bool(stores)
                if ok and size_err and len(stores) != 1: # type: ignore
                    ok = False
                for t, r, ex in (stores or []):
                    inf, dec = _tinfo(t)
                    if (r or size_err) and dec is None:
                        ok = False
                    if size_err and not inf:
                        ok = False

                if not ok:
                    emit(f"            // TODO: {stripped}")
                    if size_err:
                        se_stack.append({'verb': verb, 'f': None, 'open': False, 'block': False})
                elif not size_err:
                    for t, r, ex in stores: # type: ignore
                        inf, dec = _tinfo(t)
                        emit("            " + store_stmt(t, f"CobolHelpers.Rnd({ex}, {dec})" if r else ex))
                else:
                    t, r, ex = stores[0] # type: ignore
                    inf, dec = _tinfo(t)
                    loop_counter[0] += 1
                    k = loop_counter[0]
                    emit("            {")
                    emit(f"            decimal _s{k} = 0; bool _e{k} = false;")
                    emit(f"            try {{ _s{k} = {ex}; }} catch (DivideByZeroException) {{ _e{k} = true; }}")
                    if r:
                        emit(f"            _s{k} = CobolHelpers.Rnd(_s{k}, {dec});")
                    emit(f"            bool _f{k} = _e{k} || CobolHelpers.SizeErr(_s{k}, {inf[0]}, {inf[1]});") # type: ignore
                    emit(f"            if (!_f{k}) " + store_stmt(t, f"_s{k}"))
                    se_stack.append({'verb': verb, 'f': f"_f{k}", 'open': False, 'block': True})
                collect_names(re.sub(r'^(?:MULTIPLY|DIVIDE)\b|(?<![A-Z0-9-])ROUNDED(?![A-Z0-9-])', ' ', stripped, flags=re.IGNORECASE))
                continue
            
            m_add = re.match(r'ADD\s+(.+?)\s+TO\s+(.+?)(?:\s+GIVING\s+(.+?))?\.?$', stripped, re.IGNORECASE)
            m_sub = re.match(r'SUBTRACT\s+(.+?)\s+FROM\s+(.+?)(?:\s+GIVING\s+(.+?))?\.?$', stripped, re.IGNORECASE)
            m_cmp = re.match(r'COMPUTE\s+([A-Z0-9-]+(?:\([^()]*\))?)\s*=\s*(.+?)\.?$', stripped, re.IGNORECASE)
            if m_add or m_sub or m_cmp:
                su = stripped.upper()

                def _o(x):
                    x = hyphens_to_underscores(x.strip().strip(',').rstrip('.'))
                    return add_decimal_suffix(rewrite_subscripts(replace_figurative_constants(x)))

                def _sum(items):
                    return "(decimal)(" + items[0] + ")" + "".join(f" + ({i})" for i in items[1:])

                if re.search(r'(?<![A-Z0-9-])ROUNDED(?![A-Z0-9-])|SIZE ERROR|\*\*', su):
                    emit(f"            // TODO: {stripped}")
                elif m_cmp:
                    tgt_raw, expression = m_cmp.groups()
                    m_nv = re.fullmatch(r'FUNCTION\s+(NUMVAL(?:-C)?|INTEGER-OF-DATE)\s*\((.*)\)', expression.strip(), re.IGNORECASE)
                    if m_nv:
                        nv = {"NUMVAL": "Numval", "NUMVAL-C": "NumvalC", "INTEGER-OF-DATE": "IntegerOfDate"}[m_nv.group(1).upper()]
                        emit("            " + store_stmt(tgt_raw, f"CobolHelpers.{nv}({build_display_expr(m_nv.group(2).strip())})"))
                        continue
                    expr = rewrite_subscripts(replace_figurative_constants(hyphens_to_underscores(expression)))
                    emit("            " + store_stmt(tgt_raw, decimalize(expr)))
                else:
                    first, second, giving = (m_add or m_sub).groups() # type: ignore
                    ops = [_o(t) for t in first.replace(',', ' ').split()]
                    targets = second.replace(',', ' ').split()
                    if m_add:
                        if giving:
                            for g in giving.replace(',', ' ').split():
                                emit("            " + store_stmt(g, _sum(ops + [_o(t) for t in targets])))
                        else:
                            for t in targets:
                                emit("            " + store_stmt(t, f"(decimal)({_o(t)}) + ({_sum(ops)})"))
                    else:
                        if giving:
                            for g in giving.replace(',', ' ').split():
                                emit("            " + store_stmt(g, f"(decimal)({_o(second)}) - ({_sum(ops)})"))
                        else:
                            for t in targets:
                                emit("            " + store_stmt(t, f"(decimal)({_o(t)}) - ({_sum(ops)})"))
                collect_names(stripped)
                continue

            mv_lits = []
            mv_masked = re.sub(r"'[^']*'|\"[^\"]*\"",
                               lambda x: (mv_lits.append(x.group(0)) or f"\x01{len(mv_lits) - 1}\x01"), stripped)
            m = re.match(r'MOVE\s+(.+?)\s+TO\s+(.+)\.?$', mv_masked, re.IGNORECASE)
            if m:
                val, targets = (re.sub(r'\x01(\d+)\x01', lambda x: mv_lits[int(x.group(1))], g) for g in m.groups())
                val = val.strip()
                target_list = [t.strip() for t in re.split(r'[\s,]+', targets) if t.strip()]
                fig_ch = FIGURATIVE.get(re.sub(r'^ALL\s+', '', val, flags=re.IGNORECASE).upper())
                src_base = re.sub(r'\(.*$', '', hyphens_to_underscores(val)).upper()
                src_slice = bool(re.search(r'\(\s*[^()]*:[^()]*\)\s*$', val))      # NAME(start:len)
                src_num = (OCCNUM_MAP[src_base][8:10] if ':' not in val and src_base in OCCNUM_MAP else None) if '(' in val else NUM_MAP.get(src_base)           # a plain numeric DISPLAY field
                src_text = src_slice or (src_base in LEN_MAP and '(' not in val) or (src_base in TEXTOCC_MAP and '(' in val and ':' not in val)  # a text field, group or slice
                m_cd = re.fullmatch(r'FUNCTION\s+CURRENT-DATE\s*\(\s*(\d+)\s*:\s*(\d*)\s*\)', val, re.IGNORECASE)
                if m_cd:
                    val_norm = f"CobolHelpers.Slice(CobolHelpers.CurrentDate(), {m_cd.group(1)}, {m_cd.group(2) or -1})"
                elif re.fullmatch(r'FUNCTION\s+CURRENT-DATE', val, re.IGNORECASE):
                    val_norm = "CobolHelpers.CurrentDate()"
                elif re.fullmatch(r'DFHRESP\s*\(\s*[A-Za-z0-9-]+\s*\)', val, re.IGNORECASE):
                    val_norm = cics_names(val)
                elif re.fullmatch(r'FUNCTION\s+(?:UPPER|LOWER)-CASE\s*\(.*\)', val, re.IGNORECASE | re.DOTALL):
                    fn_m = re.fullmatch(r'FUNCTION\s+(UPPER|LOWER)-CASE\s*\((.*)\)', val, re.IGNORECASE | re.DOTALL)
                    if fn_m is None:
                        emit(f"            // TODO: {stripped}")
                        continue
                    fn_arg = build_display_expr(fn_m.group(2).strip())
                    if not fn_arg:
                        emit(f"            // TODO: {stripped}")
                        continue
                    val_norm = f"({fn_arg}).To{'Upper' if fn_m.group(1).upper() == 'UPPER' else 'Lower'}Invariant()"
                elif re.fullmatch(r'FUNCTION\s+TRIM\s*\(.*\)', val, re.IGNORECASE | re.DOTALL) and build_display_expr(val):
                    val_norm = build_display_expr(val)
                elif re.match(r'FUNCTION\s', val, re.IGNORECASE):
                    emit(f"            // TODO: {stripped}")
                    continue
                elif val.startswith("'") or val.startswith('"'):
                    val_norm = normalize_strings(val)
                elif re.fullmatch(r'-?\d+(\.\d+)?', val):
                    val_norm = add_decimal_suffix(val) if '.' in val else val
                else:
                    val_norm = clean_var(val)
                    val_norm = replace_figurative_constants(val_norm)
                    val_norm = refmod_to_get(val_norm)
                    if '(' in val and ':' not in val:
                        val_norm = rewrite_subscripts(val_norm)             # table element source: NAME(i) -> NAME[i - 1]
                collect_names(stripped)
                for t in target_list:
                    tgt = clean_var(t)
                    refmod = re.match(r'([A-Z][A-Z0-9_]*)\(([^:()]+):([^()]*)\)',
                                      t.replace('-', '_').rstrip('.'), re.IGNORECASE)
                    if refmod:
                        rname, rstart, rlen = refmod.groups()
                        rstart, rlen = rstart.strip(), rlen.strip()
                        info = PROP_MAP.get(rname.upper())
                        if info:
                            rec, off, fld_len = info
                            length = rlen if rlen else f"{fld_len} - ({rstart}) + 1"
                            emit(f"            REC_{rec}.Set((int)({off} + ({rstart}) - 1), (int)({length}), CobolHelpers.CobolStr({val_norm}));")
                        else:
                            emit(f"            // REFMOD (target not buffer-backed): {tgt} = {val_norm}")
                        continue
                    tgt = rewrite_subscripts(tgt)
                    if not tgt:
                        continue
                    tb = re.sub(r'\[.*$', '', tgt).upper()
                    if fig_ch and '[' in tgt and tb in TEXTOCC_MAP:     # MOVE SPACES / ZEROS ... TO a text table element
                        emit(f"            {tgt} = new string({fig_ch}, {TEXTOCC_MAP[tb][4]});")
                        continue
                    if tgt.upper() in JUST_MAP:                  # JUSTIFIED RIGHT: keep the right end, pad on the left
                        n_j = JUST_MAP[tgt.upper()]
                        src_j = f"CobolHelpers.FmtNum({val_norm}, {src_num[0]}, {src_num[1]})" if src_num else f"CobolHelpers.CobolStr({val_norm})"
                        emit(f"            {tgt} = new string({fig_ch}, {n_j});" if fig_ch else f"            {tgt} = CobolHelpers.Justify({src_j}, {n_j});")
                        continue
                    ed_pic = EDIT_MAP.get(tgt.upper())
                    if ed_pic:                                  # numeric-edited target: format the number through the picture
                        src_name = re.sub(r'\(.*$', '', hyphens_to_underscores(val)).upper()
                        if fig_ch == "'0'":
                            num_src = "0M"
                        elif re.fullmatch(r'-?\d+(\.\d+)?', val):
                            num_src = val_norm
                        elif TYPE_MAP.get(src_name) in ("int", "long", "decimal"):
                            num_src = f"(decimal)({val_norm})"
                        else:
                            emit(f"            // TODO: {stripped}")
                            continue
                        emit(f'            {tgt} = CobolHelpers.Edit({num_src}, "{ed_pic}");')
                        continue
                    flen = LEN_MAP.get(tgt.upper())
                    if fig_ch and flen and not NUM_MAP.get(tgt.upper()):
                        emit(f"            {tgt} = new string({fig_ch}, {flen});")
                        continue
                    info = NUM_MAP.get(tgt.upper())
                    cast = f"({info[2]})" if info and info[2] in ("int", "long") else ""
                    quoted = re.fullmatch(r"""(['"])(\d+)\1""", val)
                    if info and quoted:
                        emit(f"            {tgt} = {cast}{fit_expr(quoted.group(2), info)};")
                        continue
                    if info and src_text:                  # text -> number: the digits, right-justified
                        emit(f"            {tgt} = {cast}{fit_expr('CobolHelpers.ParseNum(' + val_norm + ')', info)};")
                    elif flen and not info and src_num:    # number -> text: the digits only (no sign, no decimal point)
                        emit(f"            {tgt} = CobolHelpers.FmtNum({val_norm}, {src_num[0]}, {src_num[1]});")
                    elif flen and not info and re.fullmatch(r'-?\d+', val):   # integer literal -> text
                        lit_digits = val.lstrip('-')
                        emit(f'            {tgt} = "{lit_digits}";')
                    elif info and not val_norm.startswith('"'):
                        emit(f"            {tgt} = {cast}{fit_expr(val_norm, info)};")
                    else:
                        emit(f"            {tgt} = {val_norm};")
                continue

            # --- MULTIPLY / DIVIDE (these were silently dropped before) ---
            if re.match(r'(MULTIPLY|DIVIDE)\s', stripped, re.IGNORECASE):
                su = stripped.upper()

                def _opr(x):
                    x = hyphens_to_underscores(x.strip().rstrip('.'))
                    x = rewrite_subscripts(replace_figurative_constants(x))
                    return add_decimal_suffix(x)

                def _store(tgt_raw, expr):
                    tgt = rewrite_subscripts(hyphens_to_underscores(tgt_raw.strip().rstrip('.')))
                    key = tgt.upper()
                    ctype = TYPE_MAP.get(key)
                    cast = f"({ctype})" if ctype in ("int", "long") else ""
                    info = NUM_MAP.get(key)
                    if info:
                        emit(f"            {tgt} = {cast}{fit_expr(expr, info)};")
                    else:
                        emit(f"            {tgt} = {cast}({expr});")

                mm = re.match(r'MULTIPLY\s+(.+?)\s+BY\s+(.+?)(?:\s+GIVING\s+(.+?))?\.?$', stripped, re.IGNORECASE)
                dm = re.match(r'DIVIDE\s+(.+?)\s+(INTO|BY)\s+(.+?)(?:\s+GIVING\s+(.+?))?\.?$', stripped, re.IGNORECASE)
                if 'ROUNDED' in su or 'REMAINDER' in su or 'SIZE ERROR' in su:
                    emit(f"            // TODO: {stripped}")
                elif mm:
                    a, b, g = mm.groups()
                    if g:
                        _store(g, f"(decimal)({_opr(a)}) * ({_opr(b)})")
                    else:
                        _store(b, f"(decimal)({_opr(b)}) * ({_opr(a)})")
                elif dm and (dm.group(2).upper() == 'INTO' or dm.group(4)):
                    a, kw, b, g = dm.groups()
                    if kw.upper() == 'INTO':
                        num, den, tgt = b, a, (g if g else b)
                    else:
                        num, den, tgt = a, b, g
                    _store(tgt, f"(decimal)({_opr(num)}) / ({_opr(den)})")
                else:
                    emit(f"            // TODO: {stripped}")
                collect_names(re.sub(r'^(MULTIPLY|DIVIDE)\b', '', stripped, flags=re.IGNORECASE))
                continue
            # --- SET condition-name TO TRUE: assign the 88-level's first value to its parent variable ---
            m_set = re.match(r'SET\s+(.+?)\s+TO\s+(TRUE|FALSE)\.?$', stripped, re.IGNORECASE)
            if m_set:
                set_names, set_val = m_set.groups()
                for nm in set_names.replace(',', ' ').split():
                    info = COND88.get(hyphens_to_underscores(nm).upper())
                    if set_val.upper() == 'TRUE' and info:
                        emit(f"            {info[0]} = {info[1]};")
                    else:
                        emit(f"            // TODO: SET {nm} TO {set_val}")
                continue

            # --- SET index TO n / UP BY n / DOWN BY n (the index statements SEARCH needs) ---
            m_setix = re.match(r'SET\s+(.+?)\s+(TO|UP\s+BY|DOWN\s+BY)\s+(\S+?)\.?$', stripped, re.IGNORECASE)
            if m_setix:
                set_t, set_op, set_v = m_setix.groups()
                set_op = re.sub(r'\s+', ' ', set_op.upper())
                set_vv = hyphens_to_underscores(set_v)
                v_lit = re.fullmatch(r'\d+', set_vv) is not None
                v_idx = set_vv.upper() in idx_set
                v_num = set_vv.upper() in NUM_MAP or set_vv.upper() in NUMBUF_MAP
                set_out, set_ok = [], True
                for set_tg in (hyphens_to_underscores(x) for x in set_t.replace(',', ' ').split()):
                    t_idx = set_tg.upper() in idx_set
                    if set_op == 'TO':
                        if t_idx and (v_lit or v_idx):
                            set_out.append(f"{set_tg} = {set_vv};")
                        elif t_idx and v_num:
                            set_out.append(f"{set_tg} = (int)({set_vv});")
                        elif v_idx and set_tg.upper() in NUM_MAP:
                            set_out.append(store_stmt(set_tg, f"(decimal)({set_vv})"))
                        else:
                            set_ok = False
                    else:
                        set_sign = '+=' if set_op == 'UP BY' else '-='
                        if t_idx and v_lit:
                            set_out.append(f"{set_tg} {set_sign} {set_vv};")
                        elif t_idx and v_num:
                            set_out.append(f"{set_tg} {set_sign} (int)({set_vv});")
                        else:
                            set_ok = False
                if set_ok and set_out:
                    for set_s in set_out:
                        emit("            " + set_s)
                else:
                    emit(f"            // TODO (not translated): {stripped}")
                continue

            # --- GO TO paragraph (resolved to a paragraph number after all paragraphs are known) ---
            m_goto = re.match(r'GO\s+TO\s+([A-Z0-9][A-Z0-9-]*)\.?$', stripped, re.IGNORECASE)
            if m_goto:
                emit(f"            //@GOTO {fix_para_name(m_goto.group(1))}")
                continue

            # --- STRING items DELIMITED BY ... INTO target ---
            if re.match(r'STRING\s', stripped, re.IGNORECASE):
                m_str = re.match(r'STRING\s+(.+?)\s+INTO\s+(\S+?)(?:\s+(?:WITH\s+)?POINTER\s+(\S+?))?(?:\s+END-STRING)?\.?$',
                                 stripped, re.IGNORECASE)
                ok, hard, str_ptr, pieces = bool(m_str), not m_str, None, []
                if m_str:
                    body_txt, target, str_ptr = m_str.groups()
                    if ':' in target or re.sub(r'\(.*$', '', hyphens_to_underscores(target)).upper() in OCCNUM_MAP:
                        ok, hard = False, True                  # slice or numeric-table target: not supported
                if ok:
                    toks = re.findall(r"'[^']*'|\"[^\"]*\"|FUNCTION\s+[A-Za-z-]+\s*\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)|\S+", body_txt)
                    pending, k = [], 0
                    while k < len(toks):
                        t = toks[k]
                        if t.upper() == 'DELIMITED':
                            k += 1
                            if k < len(toks) and toks[k].upper() == 'BY':
                                k += 1
                            d = toks[k] if k < len(toks) else ''
                            if d.upper() == 'SIZE':
                                dexpr = 'null'
                            elif d.upper() in ('SPACE', 'SPACES'):
                                dexpr = '" "'
                            else:
                                dexpr = build_display_expr(d)
                            for it in pending:
                                pieces.append(f"CobolHelpers.Delim({build_display_expr(it)}, {dexpr})")
                            pending = []
                        elif t not in (',', ';'):
                            pending.append(t)
                        k += 1
                    if pending or not pieces:
                        ok = False
                    if str_ptr and ('(' in str_ptr or hyphens_to_underscores(str_ptr).upper() not in NUMBUF_MAP):
                        ok = False
                if ok:
                    tgt = rewrite_subscripts(hyphens_to_underscores(target))
                    if str_ptr or size_err:
                        loop_counter[0] += 1
                        sk = loop_counter[0]
                        p_expr = f"(int)({hyphens_to_underscores(str_ptr)})" if str_ptr else "1"
                        emit("            {")
                        emit(f"            var _s{sk} = CobolHelpers.StringIntoP({tgt}, new string[] {{ {', '.join(pieces)} }}, {p_expr});")
                        emit(f"            {tgt} = _s{sk}.text;")
                        if str_ptr:
                            emit("            " + store_stmt(str_ptr, f"(decimal)(_s{sk}.ptr)"))
                        if size_err:
                            emit(f"            bool _f{sk} = _s{sk}.over;")
                            se_stack.append({'verb': 'STRING', 'f': f"_f{sk}", 'open': False, 'block': True})
                        else:
                            emit("            }")
                    else:
                        emit(f"            {tgt} = CobolHelpers.StringInto({tgt}, new string[] {{ {', '.join(pieces)} }});")
                else:
                    emit(f"            // TODO{' (not translated)' if hard else ''}: {stripped}")
                    if size_err:
                        se_stack.append({'verb': 'STRING', 'f': None, 'open': False, 'block': False})
                continue

            # --- INSPECT target TALLYING | REPLACING | CONVERTING ---
            m_ic = re.match(r'INSPECT\s+([A-Z0-9-]+)\(([^():]+):([^()]*)\)\s+CONVERTING\s+(\S+)\s+TO\s+(\S+?)\.?$', stripped, re.IGNORECASE)
            if m_ic:
                info = PROP_MAP.get(hyphens_to_underscores(m_ic.group(1)).upper())
                if info:
                    rec, off, fl = info
                    st = hyphens_to_underscores(m_ic.group(2).strip())
                    ln = hyphens_to_underscores(m_ic.group(3).strip()) or f"{fl} - ({st}) + 1"
                    pos = f"(int)({off} + ({st}) - 1), (int)({ln})"
                    emit(f"            REC_{rec}.Set({pos}, CobolHelpers.InspectConvert(REC_{rec}.Get({pos}), {build_display_expr(m_ic.group(4))}, {build_display_expr(m_ic.group(5))}));")
                    continue

            m_insp = re.match(r'INSPECT\s+(\S+)\s+(TALLYING|REPLACING|CONVERTING)\s+(.+?)\.?$', stripped, re.IGNORECASE)
            if (m_insp and ':' not in m_insp.group(1)
                    and re.sub(r'\(.*$', '', hyphens_to_underscores(m_insp.group(1))).upper() not in OCCNUM_MAP
                    and not re.search(r'\bBEFORE\b|\bAFTER\b', stripped, re.IGNORECASE)
                    and len(re.findall(r'\b(?:TALLYING|REPLACING|CONVERTING)\b', stripped, re.IGNORECASE)) == 1):
                insp_tgt, insp_kind, insp_rest = m_insp.groups()
                insp_kind = insp_kind.upper()
                tgt = rewrite_subscripts(hyphens_to_underscores(insp_tgt))

                def _lit(tok):
                    u = tok.upper()
                    if u in ('SPACE', 'SPACES'):
                        return '" "'
                    if u in ('ZERO', 'ZEROS', 'ZEROES'):
                        return '"0"'
                    return build_display_expr(tok)

                toks = re.findall(r"'[^']*'|\"[^\"]*\"|\S+", insp_rest)
                rules, k, ok = [], 0, True
                if insp_kind == 'CONVERTING':
                    ok = len(toks) == 3 and toks[1].upper() == 'TO'
                    if ok:
                        emit(f"            {tgt} = CobolHelpers.InspectConvert({tgt}, {_lit(toks[0])}, {_lit(toks[2])});")
                elif insp_kind == 'REPLACING':
                    while k < len(toks):
                        kind = toks[k].upper()
                        if kind == 'CHARACTERS' and k + 2 < len(toks) and toks[k + 1].upper() == 'BY':
                            rules += ['"CHARACTERS"', '""', _lit(toks[k + 2])]
                            k += 3
                        elif kind in ('ALL', 'LEADING', 'FIRST') and k + 3 < len(toks) and toks[k + 2].upper() == 'BY':
                            rules += [f'"{kind}"', _lit(toks[k + 1]), _lit(toks[k + 3])]
                            k += 4
                        else:
                            ok = False
                            break
                    ok = ok and bool(rules)
                    if ok:
                        emit(f"            {tgt} = CobolHelpers.InspectReplace({tgt}, new string[] {{ {', '.join(rules)} }});")
                else:
                    counter = hyphens_to_underscores(toks[0]) if toks else ''
                    k = 2 if len(toks) > 1 and toks[1].upper() == 'FOR' else 1
                    while k < len(toks):
                        kind = toks[k].upper()
                        if kind == 'CHARACTERS':
                            rules += ['"CHARACTERS"', '""']
                            k += 1
                        elif kind in ('ALL', 'LEADING') and k + 1 < len(toks):
                            rules += [f'"{kind}"', _lit(toks[k + 1])]
                            k += 2
                        else:
                            ok = False
                            break
                    ok = ok and bool(rules) and bool(counter)
                    if ok:
                        emit("            " + store_stmt(counter, f"(decimal)({rewrite_subscripts(counter)}) + CobolHelpers.InspectTally({tgt}, new string[] {{ {', '.join(rules)} }})"))
                if not ok:
                    emit(f"            // TODO: {stripped}")
                continue

            # --- UNSTRING source DELIMITED BY [ALL] d [OR [ALL] d2] INTO t1 t2 ... ---
            if re.match(r'UNSTRING\s', stripped, re.IGNORECASE):
                m_uns = re.match(r'UNSTRING\s+(\S+)\s+DELIMITED\s+(?:BY\s+)?(.+?)\s+INTO\s+(.+?)(?:\s+END-UNSTRING)?\.?$',
                                 stripped, re.IGNORECASE)
                ok, hard = bool(m_uns), not m_uns
                receivers, counts, u_ptr, u_tal = [], [], None, None
                if m_uns:
                    u_src, u_delim, u_tail = m_uns.groups()
                    mp = re.search(r'\s+(?:WITH\s+)?POINTER\s+(\S+)', u_tail, re.IGNORECASE)
                    if mp:
                        u_ptr, u_tail = mp.group(1), u_tail[:mp.start()] + u_tail[mp.end():]
                    mt = re.search(r'\s+TALLYING(?:\s+IN)?\s+(\S+)', u_tail, re.IGNORECASE)
                    if mt:
                        u_tal, u_tail = mt.group(1), u_tail[:mt.start()] + u_tail[mt.end():]
                    rtoks, k2 = u_tail.replace(',', ' ').split(), 0
                    while k2 < len(rtoks):
                        tk = rtoks[k2].upper()
                        if tk == 'COUNT' and receivers and counts[-1] is None:
                            k2 += 1
                            if k2 < len(rtoks) and rtoks[k2].upper() == 'IN':
                                k2 += 1
                            if k2 < len(rtoks):
                                counts[-1] = rtoks[k2]
                            else:
                                ok = False
                        elif tk in ('COUNT', 'DELIMITER'):
                            ok = False                          # DELIMITER IN is not supported yet
                            break
                        else:
                            receivers.append(rtoks[k2])
                            counts.append(None)
                        k2 += 1

                    def _bad(nm):
                        return ':' in nm or nm.count('(') != nm.count(')')

                    def _isnum(nm):
                        return bool(TYPE_MAP.get(re.sub(r'\(.*$', '', hyphens_to_underscores(nm)).upper()))

                    if not receivers or any(_bad(x) or _isnum(x) for x in receivers):
                        ok = False
                    for x in counts + [u_tal]:
                        if x and (_bad(x) or not _isnum(x)):
                            ok = False
                    if u_ptr and ('(' in u_ptr or hyphens_to_underscores(u_ptr).upper() not in NUMBUF_MAP):
                        ok = False
                if ok:
                    d_exprs, d_alls = [], []
                    for part in re.split(r'\s+OR\s+', u_delim, flags=re.IGNORECASE):
                        part = part.strip()
                        is_all = bool(re.match(r'ALL\s+', part, re.IGNORECASE))
                        if is_all:
                            part = re.sub(r'^ALL\s+', '', part, flags=re.IGNORECASE)
                        d_exprs.append('" "' if part.upper() in ('SPACE', 'SPACES') else build_display_expr(part))
                        d_alls.append('true' if is_all else 'false')
                    loop_counter[0] += 1
                    uk = loop_counter[0]
                    uv = f"_u{uk}"
                    if not (u_ptr or u_tal or any(counts) or size_err):
                        emit("            {")
                        emit(f"            var {uv} = CobolHelpers.Unstring({build_display_expr(u_src)}, new string[] {{ {', '.join(d_exprs)} }}, new bool[] {{ {', '.join(d_alls)} }}, {len(receivers)});")
                        for idx, rname in enumerate(receivers):
                            emit(f"            if ({uv}.Length > {idx}) {rewrite_subscripts(hyphens_to_underscores(rname))} = {uv}[{idx}];")
                        emit("            }")
                    else:
                        u_pexpr = f"(int)({hyphens_to_underscores(u_ptr)})" if u_ptr else "1"
                        emit("            {")
                        emit(f"            var {uv} = CobolHelpers.UnstringX({build_display_expr(u_src)}, new string[] {{ {', '.join(d_exprs)} }}, new bool[] {{ {', '.join(d_alls)} }}, {len(receivers)}, {u_pexpr});")
                        for idx, rname in enumerate(receivers):
                            rcv = rewrite_subscripts(hyphens_to_underscores(rname))
                            cnt = store_stmt(counts[idx], f"(decimal)({uv}.count[{idx}])") if counts[idx] else ""
                            emit(f"            if ({uv}.used > {idx}) {{ {rcv} = {uv}.data[{idx}]; {cnt} }}")
                        if u_ptr:
                            emit("            " + store_stmt(u_ptr, f"(decimal)({uv}.ptr)"))
                        if u_tal:
                            emit("            " + store_stmt(u_tal, f"(decimal)({rewrite_subscripts(hyphens_to_underscores(u_tal))}) + {uv}.used"))
                        if size_err:
                            emit(f"            bool _f{uk} = {uv}.over;")
                            se_stack.append({'verb': 'UNSTRING', 'f': f"_f{uk}", 'open': False, 'block': True})
                        else:
                            emit("            }")
                else:
                    emit(f"            // TODO{' (not translated)' if hard else ''}: {stripped}")
                    if size_err:
                        se_stack.append({'verb': 'UNSTRING', 'f': None, 'open': False, 'block': False})
                continue

            # --- ACCEPT target [FROM DATE | DAY | TIME | DAY-OF-WEEK] ---
            m_acc = re.match(r'ACCEPT\s+([A-Z0-9-]+)(?:\s+FROM\s+(.+?))?\.?$', stripped, re.IGNORECASE)
            if m_acc:
                a_tgt, a_src = m_acc.groups()
                tgt = hyphens_to_underscores(a_tgt)
                if a_src is None:
                    key = 'STDIN'
                else:
                    kmap = {'DATE': 'DATE', 'DATE YYYYMMDD': 'DATE8', 'DAY': 'DAY',
                            'DAY YYYYDDD': 'DAY8', 'TIME': 'TIME', 'DAY-OF-WEEK': 'DOW'}
                    key = kmap.get(re.sub(r'\s+', ' ', a_src.strip().upper()))
                info = NUM_MAP.get(tgt.upper())
                cast = f"({info[2]})" if info and info[2] in ("int", "long") else ""
                if key is None:
                    emit(f"            // TODO: {stripped}")
                elif key == 'STDIN':
                    val = fit_expr("CobolHelpers.ParseNum(_a)", info) if info else "_a"
                    emit(f"            {{ var _a = Console.ReadLine(); if (_a != null) {tgt} = {cast if info else ''}{val}; }}")
                else:
                    raw = f'CobolHelpers.SysInfo("{key}")'
                    val = fit_expr(f"CobolHelpers.ParseNum({raw})", info) if info else raw
                    emit(f"            {tgt} = {cast if info else ''}{val};")
                continue

            if re.match(r'EXEC\s+CICS\s', stripped, re.IGNORECASE):
                cx = cics_stmt(stripped, layout_fields)
                if cx is not None:
                    for cx_line in cx:
                        emit("            " + cx_line)
                    continue
            # --- EXEC CICS RETURN / XCTL: the task ends here, control never falls into the next paragraph ---
            m_cx = re.match(r'EXEC\s+CICS\s+(RETURN|XCTL)\b(.*?)\s*END-EXEC\.?$', stripped, re.IGNORECASE)
            if m_cx:
                emit(f"            // TODO (task ends here, {m_cx.group(1).upper()} not emulated): {m_cx.group(2).strip()}")
                emit("            Environment.Exit(0);")
                continue
            
            m_open = re.match(r'OPEN\s+(.+?)\.?$', stripped, re.IGNORECASE)
            if m_open:
                mode, out, ok = None, [], True
                for t in m_open.group(1).replace(',', ' ').split():
                    u = t.upper()
                    if u in ('INPUT', 'OUTPUT', 'EXTEND', 'I-O'):
                        mode = u
                    elif mode in ('INPUT', 'OUTPUT', 'EXTEND', 'I-O') and u in files and files[u]['ok']:
                        fi = files[u]
                        if fi['lit'] is not None:
                            path = '"' + fi['lit'].replace('\\', '\\\\').replace('"', '\\"') + '"'
                        elif fi['target'].replace('-', '_') in LEN_MAP:          # file name held in a variable
                            path = fi['target'].replace('-', '_') + ".Trim()"
                        else:                                  # external name: used as the file name
                            path = '"' + FILE_MAP.get(fi['target'], fi['target']).replace('\\', '\\\\') + '"' #type: ignore
                        how = f"OpenInput({path})" if mode == 'INPUT' else f"OpenIO({path})" if mode == 'I-O' else f"Open({path}, {'true' if mode == 'EXTEND' else 'false'})"
                        out.append(file_call(u, f"F_{u.replace('-', '_')}.{how}"))
                    else:
                        ok = False
                if ok and out:
                    for s in out:
                        emit("            " + s)
                else:
                    emit(f"            // TODO: {stripped}")
                continue

            m_read = re.match(r'READ\s+([A-Z0-9-]+)(?:\s+NEXT)?(?:\s+RECORD)?(?:\s+INTO\s+([A-Z0-9-]+))?(?:\s+KEY\s+(?:IS\s+)?([A-Z0-9-]+))?\.?$', stripped, re.IGNORECASE)
            if m_read:
                fname, into = m_read.group(1).upper(), m_read.group(2)
                rname = next((r for r, v in file_recs.items() if v[0] == fname), None)
                into_cs = into.replace('-', '_') if into else None
                if fname in files and files[fname]['ok'] and rname and (not m_read.group(3) or m_read.group(3).upper() in (files[fname]['keyname'], files[fname].get('altname'))) and (not into or (into_cs or '').upper() in LEN_MAP):
                    loop_counter[0] += 1
                    rv = f"_r{loop_counter[0]}"
                    size = file_recs[rname][1]
                    rec = f"REC_{rname.replace('-', '_')}"
                    emit(f"            var {rv} = F_{fname.replace('-', '_')}.{'ReadAlt' if (m_read.group(3) and m_read.group(3).upper() == files[fname].get('altname')) else 'Read'}({rec}, {size});")
                    emit("            " + file_call(fname, rv))
                    check = len(current_para["body"]) - 1 if not files[fname]['status'] else None
                    if into:
                        emit(f'            if ({rv} == "00") {into_cs} = {rec}.Get(0, {size});')
                    read_stack.append({'rv': rv, 'check': check, 'open': False})
                else:
                    emit(f"            // TODO: {stripped}")
                    read_stack.append({'rv': None, 'check': None, 'open': False})
                continue

            m_rw = re.match(r'REWRITE\s+([A-Z0-9-]+)(?:\s+FROM\s+([A-Z0-9-]+))?\.?$', stripped, re.IGNORECASE)
            if m_rw:
                rname, src = m_rw.group(1).upper(), m_rw.group(2)
                fname, size = file_recs.get(rname, (None, 0))
                src_cs = src.replace('-', '_') if src and src.upper().replace('-', '_') in LEN_MAP else None
                if fname in files and files[fname]['ok'] and files[fname].get('key') and (not src or src_cs):
                    loop_counter[0] += 1
                    rv = f"_r{loop_counter[0]}"
                    rec = f"REC_{rname.replace('-', '_')}"
                    if src:
                        emit(f"            {rec}.Set(0, {size}, {src_cs});")
                    emit(f"            var {rv} = F_{fname.replace('-', '_')}.Rewrite({rec}.Get(0, {size}));")
                    emit("            " + file_call(fname, rv))
                    check = len(current_para["body"]) - 1 if not files[fname]['status'] else None
                    read_stack.append({'rv': rv, 'check': check, 'open': False})
                else:
                    emit(f"            // TODO: {stripped}")
                    read_stack.append({'rv': None, 'check': None, 'open': False})
                continue
            
            m_inv = re.match(r'(NOT\s+)?INVALID(?:\s+KEY)?\.?$', stripped, re.IGNORECASE)
            if m_inv and read_stack:
                rd = read_stack[-1]
                test = "false" if rd['rv'] is None else f'{rd["rv"]} == "{"00" if m_inv.group(1) else "23"}"'
                emit(("            } else if (" if rd['open'] else "            if (") + test + ") {")
                rd['open'] = True
                if rd['check'] is not None and not m_inv.group(1):     # INVALID KEY handles status 23 itself
                    current_para["body"][rd['check']] = f'            if ({rd["rv"]} != "23") CobolFile.Must({rd["rv"]});'
                continue
            m_end = re.match(r'(NOT\s+)?AT\s+END\.?$', stripped, re.IGNORECASE)
            if m_end and read_stack:
                rd = read_stack[-1]
                test = "false" if rd['rv'] is None else f'{rd["rv"]} == "{"00" if m_end.group(1) else "10"}"'
                emit(("            } else if (" if rd['open'] else "            if (") + test + ") {")
                rd['open'] = True
                if rd['check'] is not None and not m_end.group(1):     # AT END handles status 10 itself
                    current_para["body"][rd['check']] = f'            if ({rd["rv"]} != "10") CobolFile.Must({rd["rv"]});'
                continue

            if stripped.rstrip('.').upper() in ("END-READ", "END-REWRITE"):
                if read_stack and read_stack.pop()['open']:
                    emit("            }")
                continue
            m_close = re.match(r'CLOSE\s+(.+?)\.?$', stripped, re.IGNORECASE)
            if m_close:
                names = m_close.group(1).upper().replace(',', ' ').split()
                if all(n in files and files[n]['ok'] for n in names):
                    for n in names:
                        emit("            " + file_call(n, f"F_{n.replace('-', '_')}.Close()"))
                else:
                    emit(f"            // TODO: {stripped}")
                continue

            m_wr = re.match(r'''WRITE\s+([A-Z0-9-]+)(?:\s+FROM\s+('[^']*'|"[^"]*"|[A-Z0-9-]+))?(?:\s+(BEFORE|AFTER)(?:\s+ADVANCING)?\s+(PAGE|\d+(?:\s+LINES?)?))?\.?$''', stripped, re.IGNORECASE)
            if m_wr:
                rname, src = m_wr.group(1).upper(), m_wr.group(2)
                adv_kw, adv_what = m_wr.group(3), m_wr.group(4)
                fname, size = file_recs.get(rname, (None, 0))
                src_cs = None
                if src and src[0] in "'\"":
                    src_cs = normalize_strings(src)
                elif src and src.upper().replace('-', '_') in LEN_MAP:
                    src_cs = src.replace('-', '_')
                adv, adv_ok = "", True
                if adv_kw:
                    is_after = adv_kw.upper() == 'AFTER'
                    if adv_what.upper() == 'PAGE':
                        adv = f", {3 if is_after else 4}, 0"
                    else:
                        n_lines = int(re.match(r'\d+', adv_what).group(0)) # type: ignore
                        adv_ok = n_lines >= 1                  # 0 lines (overprint) is not supported
                        adv = f", {1 if is_after else 2}, {n_lines}"
                    adv_ok = adv_ok and fname in files and files[fname]['lines']   # ADVANCING only on LINE SEQUENTIAL files
                if fname in files and files[fname]['ok'] and (not src or src_cs) and adv_ok:
                    rec = f"REC_{rname.replace('-', '_')}"
                    if src:
                        emit(f"            {rec}.Set(0, {size}, {src_cs});")
                    meth = f"WriteAdv({rec}.Get(0, {size}){adv})" if adv else f"Write({rec}.Get(0, {size}))"
                    emit("            " + file_call(fname, f"F_{fname.replace('-', '_')}.{meth}"))
                else:
                    emit(f"            // TODO: {stripped}")
                continue
            if re.fullmatch(r'NEXT\s+SENTENCE\.?', stripped, re.IGNORECASE):
                loop_counter[0] += 1
                ns_labels.append(loop_counter[0])
                emit(f"            goto _ns{loop_counter[0]};")
                continue
            if stripped.rstrip('.') == "STOP RUN":
                emit("            Environment.Exit(@RC@);"); continue
            if stripped.rstrip('.') == "GOBACK":
                emit("            Environment.Exit(@RC@);"); continue
            if stripped.rstrip('.') == "EXIT":
                emit("            return;"); continue
            if stripped.rstrip('.') == "CONTINUE":
                emit("            ;"); continue

            m = re.match(r'INITIALIZE\s+([A-Z0-9-]+)', stripped, re.IGNORECASE)
            if m:
                var = clean_var(m.group(1))
                stmts = INIT_MAP.get(var.upper())
                if stmts is None:
                    emit(f"            // INITIALIZE {var}  (not a known record: stubbed)")
                else:
                    for s in stmts:
                        emit("            " + s)
                collect_names(stripped)
                continue

            if re.match(r"CALL\s+'CEE3ABD'", stripped, re.IGNORECASE):
                emit('            Console.Error.WriteLine("ABEND, code " + CobolHelpers.CobolStr(ABCODE));')
                emit("            Environment.Exit((int)ABCODE);")
                continue

            if re.match(r'(READ|WRITE|OPEN|CLOSE|CALL)\s+', stripped, re.IGNORECASE):
                if stripped.upper().startswith('READ '):
                    read_stack.append({'rv': None, 'check': None, 'open': False})   # untranslated READ: its AT END / INVALID KEY bodies must not run
                emit(f"            // TODO: {stripped}")
                collect_names(stripped)
                continue
            # safety net: a statement we don't recognise must never vanish silently
            first_word = stripped.split()[0].upper().rstrip('.') if stripped.split() else ''
            if first_word and not first_word.startswith('END-'):
                emit(f"            // TODO (not translated): {stripped}")
            continue

    # ---------------------------------------------------------
    # ASSEMBLE
    # ---------------------------------------------------------
    if pending_period and current_para is not None:              # the last sentence of the program
        for _ in range(max(0, open_braces(current_para["body"]))):
            current_para["body"].append("            }")
    for k_ns in ns_labels:
        if current_para is not None:
            current_para["body"].append(f"            _ns{k_ns}: ;")
    ns_labels.clear()
    for s_open in search_stack:                                   # a SEARCH still open at the end of the program
        finish_search(s_open)
    search_stack.clear()
    # expand control-flow markers: PERFORM A THRU B -> Run(a, b); GO TO X -> throw to paragraph X
    names = [p["name"] for p in paragraphs]
    for para in paragraphs:
        new_body = []
        for ln in para["body"]:
            mt = re.match(r'\s*//@THRU (\S+) (\S+)$', ln)
            mg = re.match(r'(\s*)//@GOTO (\S+)$', ln)
            if mt:
                a, b = mt.groups()
                if a in names and b in names and names.index(a) <= names.index(b):
                    new_body.append(f"            Run({names.index(a)}, {names.index(b)});")
                else:                                  # unknown range: fall back to the endpoints
                    new_body.append(f"            {a}();")
                    new_body.append(f"            {b}();")
            elif mg:
                if mg.group(2) in names:
                    new_body.append(f"{mg.group(1)}throw new GoToException({names.index(mg.group(2))});")
                else:
                    new_body.append(f"{mg.group(1)}// TODO (GO TO unknown paragraph): {mg.group(2)}")
            else:
                new_body.append(ln)
        para["body"] = new_body
    for nm in sorted(DUP_BARE | DUP_UNRES):
        roots = ', '.join(o['root'] for o in DUP_PLAN[nm])
        why = "it is used without OF qualification" if nm in DUP_BARE else "an OF qualifier did not pick exactly one declaration"
        COPY_WARNINGS.append(f"field {nm} is declared {len(DUP_PLAN[nm])} times (in {roots}); {why}, so the first declaration is used")
    cls = "P_" + re.sub(r'\W', '_', prog) if re.search(r'EXEC\s+CICS', cobol_code, re.IGNORECASE) else "CobolProgram"
    csharp_code = "public class " + cls + " {\n"
    layout = layout_fields
    csharp_code += format_layout(layout)
    csharp_code += emit_record_buffers(layout)
    csharp_code += "    // --- Variables ---\n"
    csharp_code += "\n".join(csharp_vars) + "\n\n"
    index_names = []
    for m_ix in re.finditer(r'\bINDEXED\s+BY\s+([A-Z][A-Z0-9-]*(?:[\s,]+[A-Z][A-Z0-9-]*)*?)\s*\.', cobol_code, re.IGNORECASE):
        for nm in re.split(r'[\s,]+', m_ix.group(1).strip()):
            cs = nm.replace('-', '_')
            if cs and cs not in declared_names and cs not in index_names:
                index_names.append(cs)
                declared_names.add(cs)
    if index_names:
        csharp_code += "    // --- Table indexes (INDEXED BY) ---\n"
        csharp_code += "\n".join(f"        public static int {n};" for n in index_names) + "\n\n"
    cics_decl = set()
    cics_lines = []
    if 'EIBAID' not in declared_names and re.search(r'(?<![\w-])EIBAID(?![\w-])', cobol_code, re.IGNORECASE):
        cics_lines.append('        public static string EIBAID = " ";')
        cics_decl.add('EIBAID')
    if 'EIBCALEN' not in declared_names and re.search(r'(?<![\w-])EIBCALEN(?![\w-])', cobol_code, re.IGNORECASE):
        cics_lines.append('        public static int EIBCALEN = 0;')
        cics_decl.add('EIBCALEN')
    for nm in sorted(AID_CHARS):
        if re.search(rf'(?<![\w-]){nm}(?![\w-])', cobol_code, re.IGNORECASE):
            ch = AID_CHARS[nm]
            lit = ch if ord(ch) < 128 else f"\\u{ord(ch):04X}"
            cics_lines.append(f'        public static readonly string {nm} = "{lit}";')
            cics_decl.add(nm)
    if 'ABCODE' not in declared_names and re.search(r"CALL\s+'CEE3ABD'", cobol_code, re.IGNORECASE):
        cics_lines.append('        public static int ABCODE = 0;')
        cics_decl.add('ABCODE')

    cics_used = re.search(r'EXEC\s+CICS', cobol_code, re.IGNORECASE) is not None
    if cics_used:
        if 'EIBAID' not in declared_names and 'EIBAID' not in cics_decl:
            cics_lines.append('        public static string EIBAID = " ";')
            cics_decl.add('EIBAID')
        if 'EIBCALEN' not in declared_names and 'EIBCALEN' not in cics_decl:
            cics_lines.append('        public static int EIBCALEN = 0;')
            cics_decl.add('EIBCALEN')
    uses_rc = re.search(r'(?<![\w-])RETURN-CODE(?![\w-])', cobol_code, re.IGNORECASE) is not None
    rc_expr = "RETURN_CODE" if uses_rc else "0"
    if uses_rc and 'RETURN_CODE' not in declared_names:
        cics_lines.append('        public static int RETURN_CODE = 0;')
        cics_decl.add('RETURN_CODE')
    if cics_lines:
        csharp_code += "    // --- Built-ins (RETURN-CODE, EIB fields, DFHAID attention keys) ---\n"
        csharp_code += "\n".join(cics_lines) + "\n\n"

    init_stmts += text_value_inits(layout_fields)
    if CICS_DECLS:
        csharp_code += "    // --- BMS maps (screen fields from the .bms files, with their symbolic-map offsets) ---\n"
        csharp_code += "\n".join(CICS_DECLS.values()) + "\n\n"
    if cics_used:
        reset_lines, seen_r = [], set()
        for f_r in layout_fields:
            if f_r['level'] == 1:
                if not (f_r['redefines'] and f_r['redefines'] in seen_r):
                    reset_lines.append(f"Array.Fill(REC_{f_r['name'].replace('-', '_')}.Buf, ' ');")
                seen_r.add(f_r['name'])
        csharp_code += "    // --- a CICS task starts with fresh WORKING-STORAGE every time ---\n"
        csharp_code += "    public static void InitStorage() {\n"
        csharp_code += "\n".join("        " + s_r for s_r in reset_lines + init_stmts) + "\n"
        csharp_code += "    }\n\n    static " + cls + "() { InitStorage(); }\n\n"
    if init_stmts and not cics_used:
        csharp_code += "    // --- Initial values of COMP / COMP-3 fields (they live inside the record buffers) ---\n"
        csharp_code += "    static CobolProgram() {\n"
        csharp_code += "\n".join("        " + s for s in init_stmts) + "\n"
        csharp_code += "    }\n\n"
    unknown = sorted(referenced_names - declared_names)
    banned = {
        "MAIN","RETURN","ELSE","IF","DISPLAY","MOVE","PERFORM","COMPUTE","ADD",
        "SUBTRACT","STOP","RUN","GOBACK","END_IF","END_PERFORM","CONTINUE",
        "INITIALIZE","THRU","PIC","VALUE","STRING","INT","DECIMAL","SYSTEM",
        "CONSOLE","WRITELINE","COBOLSTR","PROCEDURE","DIVISION",
        "WORKING_STORAGE","SECTION","TRUE","FALSE","NOT","AND","OR",
        "EQUAL","FROM","GIVING","INPUT","INTO","NUMERIC","OPEN","OUTPUT",
        "READ","TO","UNTIL","USING","WRITE","CALL","CLOSE","ZERO","N","Y",
        "COBOLHELPERS","SUBSTRING","OFF","OF","IN","BY","IS","ON","AT","END",
        "RUN","THAN","THEN","WITH","WITHOUT","ACCESS","ORGANIZATION",
        "RECORD","STATUS","FILE","SELECT","FD","COPY","REDEFINES","OCCURS",
        "TIMES","USAGE","BINARY","COMP","ACCEPT","DATE","TIME",
        "I","J","K","X","Y","Z",
        "SPACE","SPACES","ZEROS","ZEROES","HIGH_VALUE","HIGH_VALUES","LOW_VALUE","LOW_VALUES","QUOTE","QUOTES","VARYING",
    }
    unknown = [n for n in unknown
               if n not in banned
               and not re.match(r'^P_\d', n)
               and not n.isdigit()
               and n not in para_names
               and n not in cics_decl]
    if unknown:
        csharp_code += "    // --- Auto-declared unknowns (dynamic stub) ---\n"
        for u in unknown:
            csharp_code += f"        public static dynamic {u} = null;\n"
        csharp_code += "\n"

    for para in paragraphs:
        csharp_code += f"    public static void {para['name']}() {{\n"
        if para["body"]:
            csharp_code += "\n".join(para["body"]).replace("@RC@", rc_expr) + "\n"
        csharp_code += "    }\n\n"

    csharp_code += "    public static readonly Action[] PARAS = new Action[] { " + ", ".join(p["name"] for p in paragraphs) + " };\n\n"
    csharp_code += "    public static void Run(int from, int to) {\n"
    csharp_code += "        int i = from;\n"
    csharp_code += "        while (i <= to) {\n"
    csharp_code += "            try { PARAS[i](); i++; }\n"
    csharp_code += "            catch (GoToException g) {\n"
    csharp_code += "                if (g.Target < from || g.Target > to) throw;\n"
    csharp_code += "                i = g.Target;\n"
    csharp_code += "            }\n"
    csharp_code += "        }\n"
    csharp_code += "    }\n\n"
    if cics_used:
        csharp_code += "    public static void Start(string aid, string comm) {\n"
        csharp_code += "        InitStorage();\n        EIBAID = aid;\n        EIBCALEN = comm.Length;\n"
        if any(f['name'] == 'DFHCOMMAREA' and f['level'] == 1 for f in layout_fields):
            csharp_code += "        REC_DFHCOMMAREA.Set(0, comm.Length, comm);\n"
        csharp_code += "        if (PARAS.Length > 0) Run(0, PARAS.Length - 1);\n"
        csharp_code += "    }\n"
    else:
        csharp_code += "    public static void Main() {\n"
        csharp_code += "        " + (f"CobolHelpers.LoadParm(REC_{proc_using}); " if proc_using else "") + "if (PARAS.Length > 0) Run(0, PARAS.Length - 1);\n"
        csharp_code += "    }\n"
    csharp_code += "}\n\n"
    unit = {'name': prog, 'cls': cls, 'code': csharp_code, 'cics': cics_used,
            'num': bool(OCCNUM_MAP), 'text': bool(TEXTOCC_MAP), 'files': bool(files)}
    if units is not None:
        units.append(unit)
        return csharp_code
    return link_units([unit])

def link_units(units):
    """One Hello.cs: every program class, then each runtime block once."""
    out = "#nullable disable\n#pragma warning disable CS0162, IL2026, IL3050, CS0252\nusing System;\n\n"
    out += "".join(u['code'] for u in units)
    cics = [u for u in units if u['cics']]
    if cics:
        out += "public static class CicsMain {\n    public static void Main() {\n"
        out += "".join(f'        Cics.Programs["{u["name"]}"] = {u["cls"]}.Start;\n' for u in cics)
        out += f'        Cics.Drive("{cics[0]["name"]}");\n    }}\n}}\n\n'
    out += RT_GOTO + RT_RECORD
    if any(u['num'] for u in units):
        out += RT_NUMARRAY
    if any(u['text'] for u in units):
        out += RT_TEXTARRAY
    out += RT_HELPERS
    if cics:
        out += cics_runtime()
    if any(u['files'] for u in units):
        out += CSHARP_FILE_CLASS
    return out

if __name__ == "__main__":
    try:
        import sys
        units = []
        for src_name in sys.argv[1:] or ["hello.cbl"]:
            with open(src_name, "r") as f:
                cobol_source = f.read()
            print("--- TRANSLATING " + src_name + " ---\n")
            prog = os.path.splitext(os.path.basename(src_name))[0].upper()
            translate_cobol_to_csharp(cobol_source, os.path.dirname(os.path.abspath(src_name)), prog, units)
        csharp_output = link_units(units)
        with open("Hello.cs", "w") as f:
            f.write(csharp_output)
        print(csharp_output)
        print("\n--- SUCCESS: Saved to Hello.cs ---")
        todos = [ln.strip() for ln in csharp_output.split('\n') if '// TODO' in ln]
        print(f"\n--- {len(todos)} statement(s) not translated (search Hello.cs for TODO) ---")
        for t in todos:
            print("   " + t)
        for w in COPY_WARNINGS:
            print("WARNING: " + w)
    except FileNotFoundError:
        print("Error: Could not find abc.cbl")