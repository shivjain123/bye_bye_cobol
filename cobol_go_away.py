#cobol_go_away.py
import re, os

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
        return f'{name}[({inner}) - 1]'
    return re.sub(r'\b([A-Z][A-Z0-9_]*)\s*\(([^()]*)\)', _replace, text)

def rewrite_class_conditions(cond):
    # NOT must be handled first, and "IS" is optional (COBOL allows X NOT NUMERIC and X IS NOT NUMERIC)
    def _num(m, neg):
        nm = m.group(1)
        info = NUMBUF_MAP.get(nm.upper())
        if info:                                    # buffer-backed number: test its raw bytes
            rec, off, sz, dec, sg, kind, ct = info
            t = f'REC_{rec}.IsNum({off}, {sz}, {"true" if sg else "false"}, "{kind}")'
        else:                                       # text field (or not buffer-backed): old digit test
            t = f'CobolHelpers.IsNumeric((object){nm})'
        return ('!' if neg else '') + t
    cond = re.sub(r'\b([A-Z][A-Z0-9_-]*)\s+(?:IS\s+)?NOT\s+NUMERIC\b',
                  lambda m: _num(m, True), cond, flags=re.IGNORECASE)
    cond = re.sub(r'\b([A-Z][A-Z0-9_-]*)\s+(?:IS\s+)?NUMERIC\b',
                  lambda m: _num(m, False), cond, flags=re.IGNORECASE)
    return cond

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
        }

        while stack and stack[-1]['level'] >= level:
            close(stack.pop())
        parent = stack[-1] if stack else None
        item['root'] = stack[0]['item']['name'] if stack else name
        item['in_occurs'] = item['occurs'] > 1 or any(g['item']['occurs'] > 1 for g in stack)
        item['has_value'] = bool(re.search(r'\bVALUES?\b', rest, re.IGNORECASE))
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
            out += f"    public static CobolRecord REC_{cs} = new CobolRecord({f['size']});\n"
        seen.add(f['name'])
    return out + "\n"

PROP_MAP = {}
INIT_MAP = {}
NUM_MAP = {}
TYPE_MAP = {}
COND88 = {}
LEN_MAP = {}   # text field/group name -> size in bytes (used to fill figurative constants)
EDIT_MAP = {}   # numeric-edited field name -> its expanded picture
TRIM_ALL_SPACES = ""   # what FUNCTION TRIM gives for an all-space argument: "" (zero length) or " " (one space, which some compilers do)
COPY_PATHS = [        # where COPY looks, after the folder of the .cbl file itself
    ".",
    r"C:\Users\shiv jain\Coding_Projects\aws-mainframe-modernization-carddemo\app\cpy",
    r"C:\Users\shiv jain\Coding_Projects\aws-mainframe-modernization-carddemo\app\cpy-bms",
]
COPY_WARNINGS = []
BINARY_TRUNCATE = True   # COMP / BINARY fields cut extra high digits down to the PIC size on every store (IBM's TRUNC(STD), GnuCOBOL's default). False lets the full binary range through (IBM's TRUNC(BIN)). Compilers differ, so it's a switch. COMP-5 is always native binary and never cut.
BUILTIN_COPYBOOKS = {"DFHAID"}   # emulated by the translator itself (attention keys): never pasted in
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
                stmts.append(f"Array.Clear({nm}, 0, {nm}.Length);")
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
        m = re.fullmatch(r'COPY\s+([A-Z0-9-]+)(\s+(?:OF|IN)\s+[A-Z0-9-]+)?(\s+REPLACING\b.*?)?\s*\.',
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
    c = rewrite_class_conditions(c)
    c = replace_figurative_constants(c)
    c = c.replace(' NOT = ', ' != ').replace(' NOT EQUAL TO ', ' != ')
    c = c.replace(' EQUAL TO ', ' == ')
    c = re.sub(r'(?<![<>!=])=(?!=)', '==', c)
    c = re.sub(r'\bAND\b', '&&', c)
    c = re.sub(r'\bOR\b', '||', c)
    c = rewrite_subscripts(c)
    c = re.sub(r'\x01(\d+)\x01', lambda m: lits[int(m.group(1))], c)   # put the quoted text back
    return normalize_strings(c)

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
                COPY_WARNINGS.append(f"numeric VALUE {v} on a FILLER is not set yet")
            continue
        if pic is None or f['in_occurs']:
            COPY_WARNINGS.append(f"VALUE {v} on {f['name']} (group or OCCURS) is not in the buffer yet")
            continue
        all_m = re.match(r'ALL\s+', v, re.IGNORECASE)
        body = v[all_m.end():] if all_m else v
        n = f['size']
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
        out.append(f"REC_{f['root'].replace('-', '_')}.Set({f['offset']}, {n}, {expr});")
    return out

SE_VERBS = ('ADD', 'SUBTRACT', 'MULTIPLY', 'DIVIDE', 'COMPUTE')
SE_HEAD = re.compile(r'(?:NOT\s+)?(?:ON\s+)?SIZE\s+ERROR(?![\w-])', re.IGNORECASE)
SE_SPLIT = re.compile(r'(?<![\w-])((?:NOT\s+)?(?:ON\s+)?SIZE\s+ERROR|END-(?:ADD|SUBTRACT|MULTIPLY|DIVIDE|COMPUTE))(?![\w-])', re.IGNORECASE)
SE_END = re.compile(r'END-(?:ADD|SUBTRACT|MULTIPLY|DIVIDE|COMPUTE)\.?', re.IGNORECASE)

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
        if re.search(r'(?<![\w-])READ(?![\w-])', m, re.IGNORECASE):
            in_read = True
        parts = [m]
        if in_read:
            parts = re.split(r'(?<![\w-])((?:NOT\s+)?AT\s+END|END-READ)(?![\w-])', m, flags=re.IGNORECASE)
            parts = [p.strip() for p in parts if p.strip()]
        if len(parts) > 1 and parts[-1] == '.':
            parts[-2:] = [parts[-2] + '.']
        if len(parts) <= 1:
            out.append(ln)
        else:
            for p in parts:
                out.append(' ' * 11 + re.sub(r'\x01(\d+)\x01', lambda x: lits[int(x.group(1))], p))
        if m.endswith('.') or 'END-READ' in m.upper():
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
                           'lines': 'LINE SEQUENTIAL' in rest,
                           'ok': not re.search(r'\b(INDEXED|RELATIVE)\b', rest)}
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
    mode = None                      # files opened for reading are not supported yet
    for t in re.findall(r'[A-Z0-9-]+', masked.upper()):
        if t == 'OPEN':
            mode = '?'
        elif mode and t in ('INPUT', 'OUTPUT', 'EXTEND', 'I-O'):
            mode = t
        elif mode and t in files:
            if mode == 'I-O':
                files[t]['ok'] = False
        else:
            mode = None
    return files, recs

CSHARP_FILE_CLASS = """public sealed class CobolFile {
    System.IO.StreamWriter w;
    System.IO.StreamReader r;
    bool eof;
    readonly bool lines, trim;
    public CobolFile(bool lines, bool trim) { this.lines = lines; this.trim = trim; }
    public string Open(string path, bool extend) {
        if (w != null || r != null) return "41";
        try { w = new System.IO.StreamWriter(path, extend, System.Text.Encoding.Latin1); w.AutoFlush = true; return "00"; }
        catch (Exception) { return "30"; }
    }
    public string OpenInput(string path) {
        if (w != null || r != null) return "41";
        if (!System.IO.File.Exists(path)) return "35";
        try { r = new System.IO.StreamReader(path, System.Text.Encoding.Latin1); eof = false; return "00"; }
        catch (Exception) { return "30"; }
    }
    public string Read(CobolRecord rec, int size) {
        if (r == null) return "47";
        if (eof) return "46";
        string s;
        if (lines) s = r.ReadLine();
        else {
            var b = new char[size];
            int n = r.ReadBlock(b, 0, size);
            s = n == 0 ? null : new string(b, 0, n);
        }
        if (s == null) { eof = true; return "10"; }
        rec.Set(0, size, s);
        return "00";
    }
    public string Write(string rec) {
        if (w == null) return "48";
        if (lines) w.WriteLine(trim ? rec.TrimEnd(' ') : rec);
        else w.Write(rec);
        return "00";
    }
    public string Close() {
        if (w == null && r == null) return "42";
        w?.Dispose(); r?.Dispose(); w = null; r = null;
        return "00";
    }
    public static void Must(string status) {
        if (status != "00") { Console.Error.WriteLine("File error, status " + status); Environment.Exit(1); }
    }
}
"""

def translate_cobol_to_csharp(cobol_code, src_dir=None):
    global PROP_MAP, INIT_MAP, NUM_MAP, LEN_MAP, EDIT_MAP, NUMBUF_MAP
    cobol_code = expand_copybooks(cobol_code, src_dir)
    cobol_code = convert_hex_literals(cobol_code)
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
    for ln in lines:
        body = ln[7:] if (len(ln) > 7 and ln[:6].strip().isdigit()) else ln
        s = body.strip()
        up = s.upper()
        if "PROCEDURE DIVISION" in up:
            in_proc = True
        is_blank_or_comment = (not s) or s.startswith('*')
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
    lines = mark_size_errors(lines)
    layout_fields = compute_layout(cobol_code)
    prop_map = PROP_MAP = build_prop_map(layout_fields)
    INIT_MAP = build_init_map(layout_fields)
    NUM_MAP = build_num_map(layout_fields)
    LEN_MAP = build_len_map(layout_fields)
    EDIT_MAP = build_edit_map(layout_fields)
    NUMBUF_MAP = build_numbuf_map(layout_fields)
    TYPE_MAP.setdefault('RETURN_CODE', 'int')      # the RETURN-CODE special register: stores into it are cast to int

    csharp_vars = []
    files, file_recs = build_file_map(cobol_code, layout_fields)
    for fname, fi in files.items():
        if fi['ok']:
            csharp_vars.append(f"        public static CobolFile F_{fname.replace('-', '_')} = new CobolFile("
                               f"{str(fi['lines']).lower()}, {str(LINE_SEQ_TRIM).lower()});")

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
    loop_counter = [0]     # numbers generated for-loops so nested ones get distinct names
    pending_period = False   # the previous statement ended with a period: it must close every open IF/loop/EVALUATE
    occurs_depth = 0    # nesting depth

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

        if current_section == "PROCEDURE" and not stripped.upper().startswith("EXEC"):
            stripped = drop_qualifiers(stripped)

        upper = stripped.upper()

        if "IDENTIFICATION DIVISION" in upper:
            current_section = "ID"; continue
        if "ENVIRONMENT DIVISION" in upper:
            current_section = "ENV"; continue
        if "DATA DIVISION" in upper:
            current_section = "DATA"; continue
        if "PROCEDURE DIVISION" in upper:
            current_section = "PROCEDURE"; continue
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
        if upper.startswith("ON ") and not upper.startswith("ON SIZE"): continue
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
                    vals = re.findall(r"'[^']*'|\"[^\"]*\"|-?\d+(?:\.\d+)?", m88.group(2))
                    if last_data_name and vals and 'THRU' not in m88.group(2).upper():
                        tests = " || ".join(f"{last_data_name} == {normalize_strings(v)}" for v in vals)
                        tests = pad_text_compares(tests)
                        COND88[cs_name.upper()] = (last_data_name, add_decimal_suffix(normalize_strings(vals[0])))
                        csharp_vars.append(f"        public static bool {cs_name} => ({tests});")
                    else:
                        csharp_vars.append(f"        public static bool {cs_name} = false;  // TODO: 88-level with THRU or no parent")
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

                        if occurs_groups:   # inside an OCCURS item -> array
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
                read_stack.clear()
                se_stack.clear()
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
            m_endar = re.match(r'END-(ADD|SUBTRACT|MULTIPLY|DIVIDE|COMPUTE)\.?$', stripped, re.IGNORECASE)
            if m_endar and se_stack and se_stack[-1]['verb'] == m_endar.group(1).upper():
                se = se_stack.pop()
                if se['open']:
                    emit("            }")
                if se['block']:
                    emit("            }")
                continue

            m_se = re.match(r'(NOT\s+)?(?:ON\s+)?SIZE\s+ERROR\.?$', stripped, re.IGNORECASE)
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
                if ok and size_err and len(stores) != 1:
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
                    for t, r, ex in stores:
                        inf, dec = _tinfo(t)
                        emit("            " + store_stmt(t, f"CobolHelpers.Rnd({ex}, {dec})" if r else ex))
                else:
                    t, r, ex = stores[0]
                    inf, dec = _tinfo(t)
                    loop_counter[0] += 1
                    k = loop_counter[0]
                    emit("            {")
                    emit(f"            decimal _s{k} = 0; bool _e{k} = false;")
                    emit(f"            try {{ _s{k} = {ex}; }} catch (DivideByZeroException) {{ _e{k} = true; }}")
                    if r:
                        emit(f"            _s{k} = CobolHelpers.Rnd(_s{k}, {dec});")
                    emit(f"            bool _f{k} = _e{k} || CobolHelpers.SizeErr(_s{k}, {inf[0]}, {inf[1]});")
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

            m = re.match(r'COMPUTE\s+([A-Z0-9-]+)\s*=\s*(.+)', stripped, re.IGNORECASE)
            if m:
                target, expression = m.groups()
                cs_target = clean_var(target)
                expr = hyphens_to_underscores(expression.rstrip('.'))
                expr = rewrite_subscripts(expr)
                expr = add_decimal_suffix(expr)
                collect_names(stripped)
                emit(f"            {cs_target} = {expr};")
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
                src_num = None if '(' in val else NUM_MAP.get(src_base)           # a plain numeric DISPLAY field
                src_text = src_slice or (src_base in LEN_MAP and '(' not in val)  # a text field, group or slice
                if re.fullmatch(r'FUNCTION\s+CURRENT-DATE', val, re.IGNORECASE):
                    val_norm = "CobolHelpers.CurrentDate()"
                elif re.fullmatch(r'DFHRESP\s*\(\s*[A-Za-z0-9-]+\s*\)', val, re.IGNORECASE):
                    val_norm = cics_names(val)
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

            # 🆕 ADD ... TO ... [GIVING ...] — apply figurative to target too
            m = re.match(r'ADD\s+(.+?)\s+TO\s+(.+?)(?:\s+GIVING\s+([A-Z0-9-]+))?\.?$',
                         stripped, re.IGNORECASE)
            if m:
                amount, target, giving = m.groups()
                amount = amount.strip()
                if not re.fullmatch(r'-?\d+(\.\d+)?', amount):
                    amount = clean_var(amount)
                    amount = replace_figurative_constants(amount)
                tgt = clean_var(target)
                tgt = replace_figurative_constants(tgt)   # 🆕 ZERO -> 0
                if giving:
                    g = clean_var(giving)
                    emit(f"            {g} = {tgt} + {amount};")
                else:
                    emit(f"            {tgt} += {amount};")
                collect_names(stripped)
                continue

            m = re.match(r'SUBTRACT\s+(.+?)\s+FROM\s+(.+?)\.?$', stripped, re.IGNORECASE)
            if m:
                amount, target = m.groups()
                amount = amount.strip()
                if not re.fullmatch(r'-?\d+(\.\d+)?', amount):
                    amount = clean_var(amount)
                    amount = replace_figurative_constants(amount)
                tgt = clean_var(target)
                tgt = replace_figurative_constants(tgt)
                emit(f"            {tgt} -= {amount};")
                collect_names(stripped)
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

            # --- GO TO paragraph (resolved to a paragraph number after all paragraphs are known) ---
            m_goto = re.match(r'GO\s+TO\s+([A-Z0-9][A-Z0-9-]*)\.?$', stripped, re.IGNORECASE)
            if m_goto:
                emit(f"            //@GOTO {fix_para_name(m_goto.group(1))}")
                continue

            # --- STRING items DELIMITED BY ... INTO target ---
            m_str = re.match(r'STRING\s+(.+?)\s+INTO\s+(\S+?)\.?$', stripped, re.IGNORECASE)
            if m_str and not re.search(r'POINTER|OVERFLOW', stripped, re.IGNORECASE):
                body_txt, target = m_str.groups()
                toks = re.findall(r"'[^']*'|\"[^\"]*\"|\S+", body_txt)
                pieces, pending, k, ok = [], [], 0, True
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
                    else:
                        pending.append(t)
                    k += 1
                if pending or not pieces:
                    ok = False
                if ok:
                    tgt = hyphens_to_underscores(target)
                    emit(f"            {tgt} = CobolHelpers.StringInto({tgt}, new string[] {{ {', '.join(pieces)} }});")
                else:
                    emit(f"            // TODO: {stripped}")
                continue

            # --- INSPECT target TALLYING | REPLACING | CONVERTING ---
            m_insp = re.match(r'INSPECT\s+(\S+)\s+(TALLYING|REPLACING|CONVERTING)\s+(.+?)\.?$', stripped, re.IGNORECASE)
            if (m_insp and not re.search(r'\bBEFORE\b|\bAFTER\b', stripped, re.IGNORECASE)
                    and len(re.findall(r'\b(?:TALLYING|REPLACING|CONVERTING)\b', stripped, re.IGNORECASE)) == 1):
                insp_tgt, insp_kind, insp_rest = m_insp.groups()
                insp_kind = insp_kind.upper()
                tgt = hyphens_to_underscores(insp_tgt)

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
                        emit("            " + store_stmt(counter, f"(decimal)({counter}) + CobolHelpers.InspectTally({tgt}, new string[] {{ {', '.join(rules)} }})"))
                if not ok:
                    emit(f"            // TODO: {stripped}")
                continue

            # --- UNSTRING source DELIMITED BY [ALL] d [OR [ALL] d2] INTO t1 t2 ... ---
            m_uns = re.match(r'UNSTRING\s+(\S+)\s+DELIMITED\s+(?:BY\s+)?(.+?)\s+INTO\s+(.+?)\.?$', stripped, re.IGNORECASE)
            if m_uns and not re.search(r'\b(COUNT|DELIMITER|TALLYING|POINTER|OVERFLOW)\b', stripped, re.IGNORECASE):
                u_src, u_delim, u_into = m_uns.groups()
                receivers = u_into.replace(',', ' ').split()
                if any(TYPE_MAP.get(hyphens_to_underscores(r).upper()) for r in receivers):
                    emit(f"            // TODO: {stripped}")          # numeric receivers: not handled yet
                    continue
                d_exprs, d_alls = [], []
                for part in re.split(r'\s+OR\s+', u_delim, flags=re.IGNORECASE):
                    part = part.strip()
                    is_all = bool(re.match(r'ALL\s+', part, re.IGNORECASE))
                    if is_all:
                        part = re.sub(r'^ALL\s+', '', part, flags=re.IGNORECASE)
                    d_exprs.append('" "' if part.upper() in ('SPACE', 'SPACES') else build_display_expr(part))
                    d_alls.append('true' if is_all else 'false')
                loop_counter[0] += 1
                uv = f"_u{loop_counter[0]}"
                emit("            {")
                emit(f"            var {uv} = CobolHelpers.Unstring({build_display_expr(u_src)}, new string[] {{ {', '.join(d_exprs)} }}, new bool[] {{ {', '.join(d_alls)} }}, {len(receivers)});")
                for idx, rname in enumerate(receivers):
                    emit(f"            if ({uv}.Length > {idx}) {hyphens_to_underscores(rname)} = {uv}[{idx}];")
                emit("            }")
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
                    elif mode in ('INPUT', 'OUTPUT', 'EXTEND') and u in files and files[u]['ok']:
                        fi = files[u]
                        if fi['lit'] is not None:
                            path = '"' + fi['lit'].replace('\\', '\\\\').replace('"', '\\"') + '"'
                        elif fi['target'].replace('-', '_') in LEN_MAP:          # file name held in a variable
                            path = fi['target'].replace('-', '_') + ".Trim()"
                        else:                                  # external name: used as the file name
                            path = '"' + fi['target'] + '"'
                        how = f"OpenInput({path})" if mode == 'INPUT' else f"Open({path}, {'true' if mode == 'EXTEND' else 'false'})"
                        out.append(file_call(u, f"F_{u.replace('-', '_')}.{how}"))
                    else:
                        ok = False
                if ok and out:
                    for s in out:
                        emit("            " + s)
                else:
                    emit(f"            // TODO: {stripped}")
                continue

            m_read = re.match(r'READ\s+([A-Z0-9-]+)(?:\s+NEXT)?(?:\s+RECORD)?(?:\s+INTO\s+([A-Z0-9-]+))?\.?$', stripped, re.IGNORECASE)
            if m_read:
                fname, into = m_read.group(1).upper(), m_read.group(2)
                rname = next((r for r, v in file_recs.items() if v[0] == fname), None)
                into_cs = into.replace('-', '_') if into else None
                assert into_cs is not None
                if fname in files and files[fname]['ok'] and rname and (not into or into_cs.upper() in LEN_MAP):
                    loop_counter[0] += 1
                    rv = f"_r{loop_counter[0]}"
                    size = file_recs[rname][1]
                    rec = f"REC_{rname.replace('-', '_')}"
                    emit(f"            var {rv} = F_{fname.replace('-', '_')}.Read({rec}, {size});")
                    emit("            " + file_call(fname, rv))
                    check = len(current_para["body"]) - 1 if not files[fname]['status'] else None
                    if into:
                        emit(f'            if ({rv} == "00") {into_cs} = {rec}.Get(0, {size});')
                    read_stack.append({'rv': rv, 'check': check, 'open': False})
                else:
                    emit(f"            // TODO: {stripped}")
                    read_stack.append({'rv': None, 'check': None, 'open': False})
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

            if stripped.rstrip('.').upper() == "END-READ":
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

            m_wr = re.match(r'''WRITE\s+([A-Z0-9-]+)(?:\s+FROM\s+('[^']*'|"[^"]*"|[A-Z0-9-]+))?\.?$''', stripped, re.IGNORECASE)
            if m_wr:
                rname, src = m_wr.group(1).upper(), m_wr.group(2)
                fname, size = file_recs.get(rname, (None, 0))
                src_cs = None
                if src and src[0] in "'\"":
                    src_cs = normalize_strings(src)
                elif src and src.upper().replace('-', '_') in LEN_MAP:
                    src_cs = src.replace('-', '_')
                if fname in files and files[fname]['ok'] and (not src or src_cs):
                    rec = f"REC_{rname.replace('-', '_')}"
                    if src:
                        emit(f"            {rec}.Set(0, {size}, {src_cs});")
                    emit("            " + file_call(fname, f"F_{fname.replace('-', '_')}.Write({rec}.Get(0, {size}))"))
                else:
                    emit(f"            // TODO: {stripped}")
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
                emit("            Environment.Exit((int)ABCODE);")
                continue

            if re.match(r'(READ|WRITE|OPEN|CLOSE|CALL)\s+', stripped, re.IGNORECASE):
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
    csharp_code = "#nullable disable\n"
    csharp_code += "#pragma warning disable CS0162, IL2026, IL3050, CS0252\n"
    csharp_code += "using System;\n\n"
    csharp_code += "public class CobolProgram {\n"
    layout = compute_layout(cobol_code)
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
    uses_rc = re.search(r'(?<![\w-])RETURN-CODE(?![\w-])', cobol_code, re.IGNORECASE) is not None
    rc_expr = "RETURN_CODE" if uses_rc else "0"
    if uses_rc and 'RETURN_CODE' not in declared_names:
        cics_lines.append('        public static int RETURN_CODE = 0;')
        cics_decl.add('RETURN_CODE')
    if cics_lines:
        csharp_code += "    // --- Built-ins (RETURN-CODE, EIB fields, DFHAID attention keys) ---\n"
        csharp_code += "\n".join(cics_lines) + "\n\n"

    init_stmts += text_value_inits(layout_fields)
    if init_stmts:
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
    csharp_code += "    public static void Main() {\n"
    csharp_code += "        if (PARAS.Length > 0) Run(0, PARAS.Length - 1);\n"
    csharp_code += "    }\n"
    csharp_code += "}\n\n"
    csharp_code += """public sealed class GoToException : Exception {
    public readonly int Target;
    public GoToException(int target) { Target = target; }
}

"""
    csharp_code += """public sealed class CobolRecord {
    public readonly char[] Buf;
    public CobolRecord(int size) {
        Buf = new char[size];
        for (int i = 0; i < size; i++) Buf[i] = ' ';
    }
    public string Get(int off, int len) => new string(Buf, off, len);
    public decimal GetNum(int off, int len, int decD, bool isSigned, string kind) {
        decimal r = 0;
        bool neg = false;
        if (kind == "D") {
            for (int i = 0; i < len; i++) {
                char c = Buf[off + i];
                int d = 0;
                if (c >= '0' && c <= '9') d = c - '0';
                else if (isSigned && i == len - 1) {
                    int p = "{ABCDEFGHI".IndexOf(c), q = "}JKLMNOPQR".IndexOf(c);
                    if (p >= 0) d = p;
                    else if (q >= 0) { d = q; neg = true; }
                }
                r = r * 10 + d;
            }
        } else if (kind == "P") {
            for (int i = 0; i < len; i++) {
                int b = Buf[off + i] & 0xFF, hi = b >> 4, lo = b & 0x0F;
                r = r * 10 + (hi > 9 ? 0 : hi);
                if (i < len - 1) r = r * 10 + (lo > 9 ? 0 : lo);
                else neg = isSigned && (lo == 0x0D || lo == 0x0B);
            }
        } else {
            long v = 0;
            for (int i = 0; i < len; i++) v = (v << 8) | (long)(Buf[off + i] & 0xFF);
            if (isSigned && len < 8 && (v & (1L << (len * 8 - 1))) != 0) v -= 1L << (len * 8);
            if (!isSigned && len == 8) r = (decimal)(ulong)v;
            else { neg = v < 0; r = Math.Abs((decimal)v); }
        }
        for (int i = 0; i < decD; i++) r /= 10;
        return neg ? -r : r;
    }
    public void SetNum(int off, int len, int decD, bool isSigned, string kind, decimal v) {
        decimal sc = 1;
        for (int i = 0; i < decD; i++) sc *= 10;
        decimal a = Math.Truncate(Math.Abs(v) * sc);
        bool neg = isSigned && v < 0 && a != 0;
        if (kind == "D") {
            string s = a.ToString("F0", System.Globalization.CultureInfo.InvariantCulture);
            if (s.Length > len) s = s.Substring(s.Length - len);
            s = s.PadLeft(len, '0');
            for (int i = 0; i < len; i++) {
                char c = s[i];
                if (isSigned && i == len - 1) c = neg ? "}JKLMNOPQR"[c - '0'] : "{ABCDEFGHI"[c - '0'];
                Buf[off + i] = c;
            }
        } else if (kind == "P") {
            int nd = len * 2 - 1;
            string s = a.ToString("F0", System.Globalization.CultureInfo.InvariantCulture);
            if (s.Length > nd) s = s.Substring(s.Length - nd);
            s = s.PadLeft(nd, '0');
            int sign = isSigned ? (neg ? 0x0D : 0x0C) : 0x0F;
            for (int i = 0; i < len; i++) {
                int hi = 2 * i < nd ? s[2 * i] - '0' : sign;
                int lo = 2 * i + 1 < nd ? s[2 * i + 1] - '0' : sign;
                Buf[off + i] = (char)((hi << 4) | lo);
            }
        } else {
            decimal lim = 18446744073709551616M;
            ulong u = (ulong)(a % lim);
            if (neg) u = unchecked(0UL - u);
            for (int i = 0; i < len; i++) Buf[off + len - 1 - i] = (char)((u >> (8 * i)) & 0xFF);
        }
    }
    public bool IsNum(int off, int len, bool isSigned, string kind) {
        if (kind == "D") {
            for (int i = 0; i < len; i++) {
                char c = Buf[off + i];
                if (c >= '0' && c <= '9') continue;
                if (isSigned && i == len - 1 && "{ABCDEFGHI}JKLMNOPQR".IndexOf(c) >= 0) continue;
                return false;
            }
            return true;
        }
        if (kind == "P") {
            for (int i = 0; i < len; i++) {
                int b = Buf[off + i] & 0xFF, hi = b >> 4, lo = b & 0x0F;
                if (hi > 9) return false;
                if (i < len - 1 ? lo > 9 : lo < 0x0A) return false;
            }
            return true;
        }
        return true;
    }
    public void Set(int off, int len, string s) {
        s = s ?? "";
        for (int i = 0; i < len; i++) Buf[off + i] = i < s.Length ? s[i] : ' ';
    }
}

"""
    csharp_code += """public static class CobolHelpers {
    public static string CobolStr(object o) => o == null ? "" : o.ToString();
    public static string Edit(decimal v, string pic) {
        pic = (pic ?? "").ToUpperInvariant();
        string tail = "";
        if (pic.EndsWith("CR") || pic.EndsWith("DB")) { tail = pic.Substring(pic.Length - 2); pic = pic.Substring(0, pic.Length - 2); }
        var cs = new System.Collections.Generic.List<char>();
        int decStart = -1;
        foreach (char ch in pic) {
            if (ch == 'V') { if (decStart < 0) decStart = cs.Count; continue; }
            cs.Add(ch);
            if (ch == '.' && decStart < 0) decStart = cs.Count;
        }
        int n = cs.Count;
        if (decStart < 0) decStart = n;
        char fl = (char)0;
        int flFirst = -1, flLast = -1;
        for (int i = 0; i < n; i++) {
            char c = cs[i];
            if (c != '$' && c != '+' && c != '-') continue;
            int cnt = 0, last = i;
            for (int j = i; j < n && (cs[j] == c || cs[j] == ','); j++) if (cs[j] == c) { cnt++; last = j; }
            if (cnt >= 2) { fl = c; flFirst = i; flLast = last; }
            break;
        }
        var dig = new bool[n];
        int intPos = 0, decPos = 0;
        for (int i = 0; i < n; i++) {
            char c = cs[i];
            bool d = c == '9' || c == 'Z' || c == '*' || (fl != (char)0 && c == fl && i > flFirst && i <= flLast);
            dig[i] = d;
            if (d) { if (i < decStart) intPos++; else decPos++; }
        }
        decimal scale = 1;
        for (int i = 0; i < decPos; i++) scale *= 10;
        string ds = Math.Truncate(Math.Abs(v) * scale).ToString("F0", System.Globalization.CultureInfo.InvariantCulture);
        int total = intPos + decPos;
        ds = ds.PadLeft(total, '0');
        if (ds.Length > total) ds = ds.Substring(ds.Length - total);
        bool neg = v < 0 && ds.Trim('0').Length > 0;
        char fill = cs.Contains('*') ? '*' : ' ';
        char sgn = fl == '+' ? (neg ? '-' : '+') : fl == '-' ? (neg ? '-' : ' ') : '$';
        var o = new char[n];
        int di = 0;
        bool started = false;
        for (int i = 0; i < n; i++) {
            char c = cs[i];
            if (dig[i]) {
                char g = ds[di++];
                if (!started && c != '9' && g == '0') { o[i] = fill; continue; }
                if (!started) {
                    started = true;
                    if (fl != (char)0) { int sp = Math.Min(i - 1, flLast); if (sp >= flFirst) o[sp] = sgn; }
                }
                o[i] = g;
            }
            else if (fl != (char)0 && c == fl && i == flFirst) o[i] = fill;
            else if (c == ',') o[i] = started ? ',' : fill;
            else if (c == 'B') o[i] = ' ';
            else if (c == '$') o[i] = '$';
            else if (c == '+') o[i] = neg ? '-' : '+';
            else if (c == '-') o[i] = neg ? '-' : ' ';
            else o[i] = c;
        }
        return new string(o) + (tail.Length > 0 ? (neg ? tail : "  ") : "");
    }
    public static string Trim(string s, string how, string whenEmpty) {
        s = s ?? "";
        string r = how == "L" ? s.TrimStart(' ') : how == "T" ? s.TrimEnd(' ') : s.Trim(' ');
        return r.Length == 0 ? whenEmpty : r;
    }
    public static string Slice(object o, int start, int len) {
        string s = o == null ? "" : o.ToString();
        int from = start - 1;
        if (len < 0) len = Math.Max(0, s.Length - from);
        var sb = new System.Text.StringBuilder(len);
        for (int i = 0; i < len; i++) { int k = from + i; sb.Append(k >= 0 && k < s.Length ? s[k] : ' '); }
        return sb.ToString();
    }
    public static string CurrentDate() {
        var n = DateTimeOffset.Now;
        var ic = System.Globalization.CultureInfo.InvariantCulture;
        var off = n.Offset;
        return n.ToString("yyyyMMddHHmmss", ic) + (n.Millisecond / 10).ToString("00", ic)
             + (off < TimeSpan.Zero ? "-" : "+")
             + Math.Abs(off.Hours).ToString("00", ic) + Math.Abs(off.Minutes).ToString("00", ic);
    }
    public static int Cmp(string a, string b) {
        a = a ?? ""; b = b ?? "";
        int n = Math.Max(a.Length, b.Length);
        for (int i = 0; i < n; i++) {
            char x = i < a.Length ? a[i] : ' ', y = i < b.Length ? b[i] : ' ';
            if (x != y) return x < y ? -1 : 1;
        }
        return 0;
    }
    public static string SysInfo(string kind) {
        var n = DateTime.Now;
        var ic = System.Globalization.CultureInfo.InvariantCulture;
        switch (kind) {
            case "DATE":  return n.ToString("yyMMdd", ic);
            case "DATE8": return n.ToString("yyyyMMdd", ic);
            case "DAY":   return n.ToString("yy", ic) + n.DayOfYear.ToString("000", ic);
            case "DAY8":  return n.ToString("yyyy", ic) + n.DayOfYear.ToString("000", ic);
            case "TIME":  return n.ToString("HHmmss", ic) + (n.Millisecond / 10).ToString("00", ic);
            case "DOW":   return (((int)n.DayOfWeek + 6) % 7 + 1).ToString(ic);
        }
        return "";
    }
    public static decimal ParseNum(string s) {
        decimal v;
        return decimal.TryParse((s ?? "").Trim(), System.Globalization.NumberStyles.Number,
                                System.Globalization.CultureInfo.InvariantCulture, out v) ? v : 0;
    }
    public static decimal FitS(decimal v, int intDigits, int decDigits) {
        decimal f = Fit(v, intDigits, decDigits);
        return v < 0 ? -f : f;
    }
    public static string FmtNumS(decimal v, int intDigits, int decDigits, bool overpunch) {
        string digits = FmtNum(v, intDigits, decDigits);
        bool neg = v < 0 && digits.Trim('0').Length > 0;
        if (!overpunch) return (neg ? "-" : "+") + digits;
        const string pos = "{ABCDEFGHI", negs = "}JKLMNOPQR";
        int last = digits[digits.Length - 1] - '0';
        return digits.Substring(0, digits.Length - 1) + (neg ? negs[last] : pos[last]);
    }
    public static string[] Unstring(string src, string[] delims, bool[] alls, int receivers) {
        src = src ?? "";
        var res = new System.Collections.Generic.List<string>();
        int pos = 0;
        while (res.Count < receivers && pos < src.Length) {
            int best = -1, bi = -1;
            for (int q = 0; q < delims.Length; q++) {
                if (string.IsNullOrEmpty(delims[q])) continue;
                int k = src.IndexOf(delims[q], pos, StringComparison.Ordinal);
                if (k >= 0 && (best < 0 || k < best)) { best = k; bi = q; }
            }
            if (best < 0) { res.Add(src.Substring(pos)); pos = src.Length; break; }
            res.Add(src.Substring(pos, best - pos));
            pos = best + delims[bi].Length;
            if (alls[bi]) {
                while (pos + delims[bi].Length <= src.Length &&
                       string.CompareOrdinal(src, pos, delims[bi], 0, delims[bi].Length) == 0)
                    pos += delims[bi].Length;
            }
        }
        return res.ToArray();
    }
    public static string InspectReplace(string s, string[] r) {
        s = s ?? "";
        int n = r.Length / 3;
        int[] lead = new int[n];
        bool[] used = new bool[n];
        var sb = new System.Text.StringBuilder();
        int i = 0;
        while (i < s.Length) {
            bool hit = false;
            for (int q = 0; q < n && !hit; q++) {
                string kind = r[q * 3], from = r[q * 3 + 1], to = r[q * 3 + 2];
                int len = kind == "CHARACTERS" ? 1 : from.Length;
                if (len == 0 || i + len > s.Length) continue;
                if (kind != "CHARACTERS" && string.CompareOrdinal(s, i, from, 0, len) != 0) continue;
                if (kind == "LEADING" && i != lead[q]) continue;
                if (kind == "FIRST" && used[q]) continue;
                sb.Append(to);
                if (kind == "LEADING") lead[q] = i + len;
                if (kind == "FIRST") used[q] = true;
                i += len;
                hit = true;
            }
            if (!hit) { sb.Append(s[i]); i++; }
        }
        return sb.ToString();
    }
    public static int InspectTally(string s, string[] r) {
        s = s ?? "";
        int n = r.Length / 2, count = 0, i = 0;
        int[] lead = new int[n];
        while (i < s.Length) {
            bool hit = false;
            for (int q = 0; q < n && !hit; q++) {
                string kind = r[q * 2], pat = r[q * 2 + 1];
                int len = kind == "CHARACTERS" ? 1 : pat.Length;
                if (len == 0 || i + len > s.Length) continue;
                if (kind != "CHARACTERS" && string.CompareOrdinal(s, i, pat, 0, len) != 0) continue;
                if (kind == "LEADING" && i != lead[q]) continue;
                if (kind == "LEADING") lead[q] = i + len;
                count++; i += len; hit = true;
            }
            if (!hit) i++;
        }
        return count;
    }
    public static string InspectConvert(string s, string from, string to) {
        s = s ?? "";
        var sb = new System.Text.StringBuilder(s.Length);
        foreach (char c in s) {
            int k = from.IndexOf(c);
            sb.Append(k >= 0 && k < to.Length ? to[k] : c);
        }
        return sb.ToString();
    }
    public static string Delim(string s, string d) {
        s = s ?? "";
        if (d == null || d.Length == 0) return s;
        int k = s.IndexOf(d, StringComparison.Ordinal);
        return k < 0 ? s : s.Substring(0, k);
    }
    public static string StringInto(string current, string[] parts) {
        string joined = string.Concat(parts);
        current = current ?? "";
        if (current.Length == 0) return joined;
        if (joined.Length >= current.Length) return joined.Substring(0, current.Length);
        return joined + current.Substring(joined.Length);
    }
    public static decimal Rnd(decimal v, int decDigits) => Math.Round(v, decDigits, MidpointRounding.AwayFromZero);
    public static bool SizeErr(decimal v, int intDigits, int decDigits) {
        decimal scale = 1;
        for (int i = 0; i < decDigits; i++) scale *= 10;
        decimal limit = 1;
        for (int i = 0; i < intDigits + decDigits; i++) limit *= 10;
        return Math.Truncate(Math.Abs(v) * scale) >= limit;
    }
    public static decimal Fit(decimal v, int intDigits, int decDigits) {
        decimal scale = 1;
        for (int i = 0; i < decDigits; i++) scale *= 10;
        decimal limit = 1;
        for (int i = 0; i < intDigits + decDigits; i++) limit *= 10;
        decimal a = Math.Truncate(Math.Abs(v) * scale);
        return (a % limit) / scale;
    }
    public static string FmtNum(decimal v, int intDigits, int decDigits) {
        decimal scaled = Math.Abs(v);
        for (int i = 0; i < decDigits; i++) scaled *= 10;
        string s = ((long)Math.Truncate(scaled)).ToString().PadLeft(intDigits + decDigits, '0');
        return s.Length > intDigits + decDigits ? s.Substring(s.Length - (intDigits + decDigits)) : s;
    }
    public static bool IsNumeric(object o) {
        string s = o == null ? "" : o.ToString();
        if (s.Length == 0) return false;
        foreach (char c in s) if (c < '0' || c > '9') return false;
        return true;
    }
}
"""
    if files:
        csharp_code += CSHARP_FILE_CLASS
    return csharp_code

if __name__ == "__main__":
    try:
        import sys
        src_name = sys.argv[1] if len(sys.argv) > 1 else "hello.cbl"
        with open(src_name, "r") as f:
            cobol_source = f.read()
        print("--- TRANSLATING COBOL TO C# ---\n")
        csharp_output = translate_cobol_to_csharp(cobol_source, os.path.dirname(os.path.abspath(src_name)))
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
        seen = {}
        for fld in compute_layout(cobol_source):
            if fld['name'] != 'FILLER':
                seen.setdefault(fld['name'], []).append(fld['root'])
        for nm, roots in seen.items():
            if len(roots) > 1:
                print(f"WARNING: field {nm} is declared {len(roots)} times (in {', '.join(roots)}); "
                      f"OF qualification is dropped, so only the first declaration is used")
    except FileNotFoundError:
        print("Error: Could not find hello.cbl")