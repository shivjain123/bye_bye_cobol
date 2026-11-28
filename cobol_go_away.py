#cobol_go_away.py
import re

def map_pic_to_csharp(pic):
    pic = pic.upper()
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

def pad_text_compares(cond):
    """COBOL pads the shorter side with spaces when comparing text, so pad literals to the field's length."""
    def _pad(name, lit):
        info = PROP_MAP.get(name.upper())
        if info and len(lit) < info[2]:
            return lit.ljust(info[2])
        return lit
    cond = re.sub(r'\b([A-Za-z][A-Za-z0-9_]*)\s*(==|!=)\s*"([^"]*)"',
                  lambda m: f'{m.group(1)} {m.group(2)} "{_pad(m.group(1), m.group(3))}"', cond)
    cond = re.sub(r'"([^"]*)"\s*(==|!=)\s*([A-Za-z][A-Za-z0-9_]*)\b',
                  lambda m: f'"{_pad(m.group(3), m.group(1))}" {m.group(2)} {m.group(3)}', cond)
    return cond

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
    return text

def build_display_expr(content):
    content = normalize_strings(content)
    tokens = re.findall(r'"[^"]*"|[A-Z0-9_.\-]+\([^()]*:[^()]*\)|[A-Z0-9_.\-]+', content, re.IGNORECASE)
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
        elif '(' in tok and ':' in tok:
            g = refmod_to_get(tok)
            if g == tok:                       # not buffer-backed: fall back to the whole field
                g = tok.split('(')[0].replace('-', '_')
            parts.append(f'CobolHelpers.CobolStr({g})')
        else:
            var = tok.replace('-', '_').replace('.', '_')
            info = NUM_MAP.get(var.upper())
            if info:
                parts.append(f'CobolHelpers.FmtNum({var}, {info[0]}, {info[1]})')
            else:
                parts.append(f'CobolHelpers.CobolStr({var})')
    if len(parts) == 1:
        return parts[0]
    return " + ".join(parts)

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
    cond = re.sub(r'\b([A-Z][A-Z0-9_-]*)\s+(?:IS\s+)?NOT\s+NUMERIC\b',
                  r'!CobolHelpers.IsNumeric((object)\1)', cond, flags=re.IGNORECASE)
    cond = re.sub(r'\b([A-Z][A-Z0-9_-]*)\s+(?:IS\s+)?NUMERIC\b',
                  r'CobolHelpers.IsNumeric((object)\1)', cond, flags=re.IGNORECASE)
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
        pic = re.search(r'\bPIC(?:TURE)?\s+(?:IS\s+)?([A-Z0-9()]+)', rest, re.IGNORECASE)
        usage = re.search(r'\b(COMPUTATIONAL-[0-9]|COMP-[0-9]|PACKED-DECIMAL|COMPUTATIONAL|COMP|BINARY)\b',
                          rest, re.IGNORECASE)
        occ = re.search(r'\bOCCURS\s+(\d+)', rest, re.IGNORECASE)

        item = {
            'level': level, 'name': name,
            'redefines': rd.group(1).upper() if rd else None,
            'occurs': int(occ.group(1)) if occ else 1,
            'pic': pic.group(1) if pic else None,
            'usage': usage.group(1).upper() if usage else None,
        }

        while stack and stack[-1]['level'] >= level:
            close(stack.pop())
        parent = stack[-1] if stack else None
        item['root'] = stack[0]['item']['name'] if stack else name
        item['in_occurs'] = item['occurs'] > 1 or any(g['item']['occurs'] > 1 for g in stack)
        item['has_value'] = bool(re.search(r'\bVALUES?\b', rest, re.IGNORECASE))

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
def refmod_to_get(text):
    """Replace NAME(start:len) slice reads with REC_x.Get(...) when NAME is buffer-backed."""
    def _fix(s):
        return re.sub(r'(?<=\w)-(?=\w)', '_', s.strip())
    def _r(m):
        info = PROP_MAP.get(m.group(1).replace('-', '_').upper())
        if not info:
            return m.group(0)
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
        is_text = pic is None or 'X' in pic.upper() or 'A' in pic.upper()   # pic None = group item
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
            elif not is_text:
                stmts.append(f"{nm} = 0;")
            elif m['has_value']:
                stmts.append(f"{nm} = new string(' ', {m['size']});")
            elif f['pic'] is not None:         # a lone text field backed by the buffer
                stmts.append(f'{nm} = "";')
        out[f['name'].replace('-', '_').upper()] = stmts
    return out

def build_num_map(fields):
    """Plain unsigned DISPLAY numerics: NAME -> (integer digits, decimal digits)."""
    out = {}
    for f in fields:
        pic = f['pic']
        if pic is None or f['usage'] is not None or f['in_occurs'] or f['name'] == 'FILLER':
            continue
        p = re.sub(r'(.)\((\d+)\)', lambda m: m.group(1) * int(m.group(2)), pic.upper())
        if 'X' in p or 'A' in p or 'S' in p:        # text and signed fields: not handled here
            continue
        left, _, right = p.partition('V')
        out[f['name'].replace('-', '_').upper()] = (left.count('9'), right.count('9'), map_pic_to_csharp(pic))
    return out

def convert_cond(cond):
    """COBOL condition text -> C# condition (same rules the IF handler uses)."""
    cond = hyphens_to_underscores(cond.rstrip('.'))
    cond = rewrite_class_conditions(cond)
    cond = replace_figurative_constants(cond)
    cond = cond.replace(' NOT = ', ' != ').replace(' NOT EQUAL TO ', ' != ')
    cond = cond.replace(' EQUAL TO ', ' == ')
    cond = re.sub(r'(?<![<>!=])=(?!=)', '==', cond)
    cond = re.sub(r'\bAND\b', '&&', cond)
    cond = re.sub(r'\bOR\b', '||', cond)
    cond = rewrite_subscripts(cond)
    cond = normalize_strings(cond)
    return cond

def translate_cobol_to_csharp(cobol_code):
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
    for ln in lines:
        body = ln[7:] if (len(ln) > 7 and ln[:6].strip().isdigit()) else ln
        s = body.strip()
        up = s.upper()
        if "PROCEDURE DIVISION" in up:
            in_proc = True
        is_blank_or_comment = (not s) or s.startswith('*')
        is_area_a = len(ln) > 7 and ln[7] != ' '          # paragraph headers start in Area A
        first = up.split(None, 1)[0].rstrip('.') if up else ''
        starts_stmt = first in STMT_STARTERS or first.startswith('END-')
        if (in_proc and last_idx is not None and not is_blank_or_comment and not is_area_a
                and not starts_stmt and "PROCEDURE DIVISION" not in up):
            merged[last_idx] = merged[last_idx].rstrip() + ' ' + s
        else:
            merged.append(ln)
            if not is_blank_or_comment:
                last_idx = len(merged) - 1
    lines = merged
    global PROP_MAP, INIT_MAP, NUM_MAP
    layout_fields = compute_layout(cobol_code)
    prop_map = PROP_MAP = build_prop_map(layout_fields)
    INIT_MAP = build_init_map(layout_fields)
    NUM_MAP = build_num_map(layout_fields)

    csharp_vars = []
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
        if upper.startswith("ON "): continue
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
                        csharp_vars.append(f"        public static bool {cs_name} => ({tests});")
                    else:
                        csharp_vars.append(f"        public static bool {cs_name} = false;  // TODO: 88-level with THRU or no parent")
                continue

            # --- level/name head: runs for EVERY declaration line (group or elementary) ---
            m_head = re.match(r'(\d{2})\s+([A-Z0-9][A-Z0-9-]*)', stripped, re.IGNORECASE)
            if not m_head:
                continue

            level_int = int(m_head.group(1))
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

            m = re.match(
                r'(\d{2})\s+([A-Z0-9][A-Z0-9-]*)\s+'
                r'(?:(?:REDEFINES\s+[A-Z0-9-]+\s+)?PIC\s+([A-Z0-9()VSX]+))?'
                r'(?:\s+(?:USAGE\s+(?:IS\s+)?)?(COMP-[0-9]|COMPUTATIONAL(?:-[0-9])?|COMP|BINARY|PACKED-DECIMAL|DISPLAY))?'
                r'(?:\s+VALUE\s+(.+?))?\.?$',
                decl, re.IGNORECASE
            )
            if m:
                level, name, pic, usage, value = m.groups()
                cs_name = name.replace('-', '_')

                if cs_name not in declared_names:
                    declared_names.add(cs_name)
                    if pic is not None:
                        cs_type = map_pic_to_csharp(pic)
                        init = ""
                        if value:
                            v = value.strip().rstrip('.')
                            if cs_type == "string":
                                init = f" = {normalize_strings(v)}"
                            elif cs_type == "int":
                                init = f" = {v}"
                            elif cs_type == "decimal":
                                init = f" = {add_decimal_suffix(v)}"

                        if occurs_groups:   # inside an OCCURS item -> array
                            n = list(occurs_groups.values())[-1][1]
                            csharp_vars.append(f"        public static {cs_type}[] {cs_name} = new {cs_type}[{n}];")
                        elif cs_type == "string" and not value and cs_name.upper() in prop_map:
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
                cond = stripped[3:].strip().rstrip('.')
                cond = hyphens_to_underscores(cond)
                cond = rewrite_class_conditions(cond)
                cond = replace_figurative_constants(cond)
                cond = cond.replace(' NOT = ', ' != ').replace(' NOT EQUAL TO ', ' != ')
                cond = cond.replace(' EQUAL TO ', ' == ')
                cond = re.sub(r'(?<![<>!=])=(?!=)', '==', cond)
                cond = re.sub(r'\bAND\b', '&&', cond)
                cond = re.sub(r'\bOR\b', '||', cond)
                cond = rewrite_subscripts(cond)
                cond = normalize_strings(cond)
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
                cond = hyphens_to_underscores(m_until.group(1).strip().rstrip('.'))
                cond = rewrite_class_conditions(cond)
                cond = replace_figurative_constants(cond)
                cond = cond.replace(' NOT = ', ' != ').replace(' NOT EQUAL TO ', ' != ')
                cond = cond.replace(' EQUAL TO ', ' == ')
                cond = re.sub(r'(?<![<>!=])=(?!=)', '==', cond)
                cond = f"!({cond})"
                cond = re.sub(r'\bAND\b', '&&', cond)
                cond = re.sub(r'\bOR\b', '||', cond)
                cond = rewrite_subscripts(cond)
                cond = normalize_strings(cond)
                collect_names(stripped)
                emit(f"            while ({cond}) {{")
                continue

            m_perf_var = re.match(
                r'PERFORM\s+VARYING\s+([A-Z0-9-]+)\s+FROM\s+(.+?)\s+BY\s+(.+?)\s+UNTIL\s+(.+)',
                stripped, re.IGNORECASE)
            if m_perf_var:
                var, start, step, cond = m_perf_var.groups()
                cond = cond.rstrip('.')
                cs_var = var.replace('-', '_')
                if ">" in cond:
                    cond = cond.replace(">", "<=")
                elif "<" in cond:
                    cond = cond.replace("<", ">=")
                cond = cond.replace('-', '_')
                cond = re.sub(r'\bAND\b', '&&', cond)
                cond = re.sub(r'\bOR\b', '||', cond)
                cond = normalize_strings(cond)
                emit(f"            for ({cs_var} = {start}; {cond}; {cs_var} += {step}) {{")
                continue

            if stripped.rstrip('.') == "END-PERFORM":
                emit("            }")
                continue

            if stripped.startswith("DISPLAY "):
                content = stripped[len("DISPLAY "):].strip().rstrip('.')
                expr = build_display_expr(content)
                if expr:
                    emit(f"            Console.WriteLine({expr});")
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

            m = re.match(r'MOVE\s+(.+?)\s+TO\s+(.+)\.?$', stripped, re.IGNORECASE)
            if m:
                val, targets = m.groups()
                val = val.strip()
                target_list = [t.strip() for t in re.split(r'[\s,]+', targets) if t.strip()]
                if val.startswith("'") or val.startswith('"'):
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
                    info = NUM_MAP.get(tgt.upper())
                    if info and not val_norm.startswith('"'):
                        cast = f"({info[2]})" if info[2] in ("int", "long") else ""
                        emit(f"            {tgt} = {cast}CobolHelpers.Fit({val_norm}, {info[0]}, {info[1]});")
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

            if stripped.rstrip('.') == "STOP RUN":
                emit("            Environment.Exit(0);"); continue
            if stripped.rstrip('.') == "GOBACK":
                emit("            Environment.Exit(0);"); continue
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

    # ---------------------------------------------------------
    # ASSEMBLE
    # ---------------------------------------------------------
    # expand "PERFORM A THRU B" markers into calls for every paragraph from A to B
    names = [p["name"] for p in paragraphs]
    for para in paragraphs:
        new_body = []
        for ln in para["body"]:
            mt = re.match(r'\s*//@THRU (\S+) (\S+)$', ln)
            if mt:
                a, b = mt.groups()
                if a in names and b in names and names.index(a) <= names.index(b):
                    for nm in names[names.index(a):names.index(b) + 1]:
                        new_body.append(f"            {nm}();")
                else:                                  # unknown range: fall back to the endpoints
                    new_body.append(f"            {a}();")
                    new_body.append(f"            {b}();")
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
    }
    unknown = [n for n in unknown
               if n not in banned
               and not re.match(r'^P_\d', n)
               and not n.isdigit()
               and n not in para_names]
    if unknown:
        csharp_code += "    // --- Auto-declared unknowns (dynamic stub) ---\n"
        for u in unknown:
            csharp_code += f"        public static dynamic {u} = null;\n"
        csharp_code += "\n"

    for para in paragraphs:
        csharp_code += f"    public static void {para['name']}() {{\n"
        if para["body"]:
            csharp_code += "\n".join(para["body"]) + "\n"
        csharp_code += "    }\n\n"

    csharp_code += "    public static void Main() {\n"
    for para in paragraphs:                      # COBOL falls through paragraph after paragraph
        csharp_code += f"        {para['name']}();\n"
    csharp_code += "    }\n"
    csharp_code += "}\n\n"
    csharp_code += """public sealed class CobolRecord {
    public readonly char[] Buf;
    public CobolRecord(int size) {
        Buf = new char[size];
        for (int i = 0; i < size; i++) Buf[i] = ' ';
    }
    public string Get(int off, int len) => new string(Buf, off, len);
    public void Set(int off, int len, string s) {
        s = s ?? "";
        for (int i = 0; i < len; i++) Buf[off + i] = i < s.Length ? s[i] : ' ';
    }
}

"""
    csharp_code += """public static class CobolHelpers {
    public static string CobolStr(object o) => o == null ? "" : o.ToString();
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
    return csharp_code

if __name__ == "__main__":
    try:
        import sys
        src_name = sys.argv[1] if len(sys.argv) > 1 else "hello.cbl"
        with open(src_name, "r") as f:
            cobol_source = f.read()
        print("--- TRANSLATING COBOL TO C# ---\n")
        csharp_output = translate_cobol_to_csharp(cobol_source)
        with open("Hello.cs", "w") as f:
            f.write(csharp_output)
        print(csharp_output)
        print("\n--- SUCCESS: Saved to Hello.cs ---")
    except FileNotFoundError:
        print("Error: Could not find hello.cbl")