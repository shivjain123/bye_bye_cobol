# cobol_cics.py
# CICS support for cobol_go_away.py: BMS screen definitions and the C# terminal emulator that every CICS program carries.
import os, re

BMS_PATHS = [
    r"C:\Users\shiv jain\Coding_Projects\aws-mainframe-modernization-carddemo\app\bms",
    ".",
]
_DATA = r"C:\Users\shiv jain\Coding_Projects\aws-mainframe-modernization-carddemo\app\data\ASCII"
CICS_FILES = {      # CICS dataset name -> data file on disk (a record is found by the first bytes of each line)
    "USRSEC": "usrsec.txt",
    "ACCTDAT": _DATA + r"\acctdata.txt",
    "CARDDAT": _DATA + r"\carddata.txt",
    "CUSTDAT": _DATA + r"\custdata.txt",
    "CCXREF": _DATA + r"\cardxref.txt",
    "TRANSACT": "tranfile.txt",
    "CXACAIX": _DATA + r"\cardxref.txt",
}

CICS_KEY_AT = {"CXACAIX": 25}   # datasets whose search key is not at the start of the record

def bms_operands(text):
    """Split a BMS operand field at commas (not inside quotes or brackets); the first blank ends it (the rest is a comment)."""
    out, buf, depth, q, i, n = [], "", 0, False, 0, len(text)
    while i < n:
        ch = text[i]
        if q:
            buf += ch
            if ch == "'":
                if i + 1 < n and text[i + 1] == "'":
                    buf += "'"
                    i += 1
                else:
                    q = False
        elif ch == "'":
            q = True
            buf += ch
        elif ch == "(":
            depth += 1
            buf += ch
        elif ch == ")":
            depth -= 1
            buf += ch
        elif ch == "," and depth == 0:
            out.append(buf)
            buf = ""
            while i + 1 < n and text[i + 1] == " ":
                i += 1
        elif ch == " " and depth == 0:
            break
        else:
            buf += ch
        i += 1
    if buf:
        out.append(buf)
    return out

_BMS_CACHE = {}

def parse_bms(path):
    """BMS source -> {MAPNAME: {'fields': [{name, row, col, len, attrs, color, initial}, ...]}}."""
    if path in _BMS_CACHE:
        return _BMS_CACHE[path]
    with open(path, "r", errors="replace") as f:
        raw = f.read().split("\n")
    logical, cur = [], None
    for ln in raw:                      # a line with a character in column 72 continues; the next one resumes at column 16
        ln = ln.rstrip("\r")
        if cur is None and (ln.startswith("*") or not ln.strip()):
            continue
        cont = cur is not None
        part = (ln[15:71] if cont else ln[:71]).ljust(56 if cont else 71)
        cur = (cur or "") + part
        if len(ln) >= 72 and ln[71] != " ":
            continue
        logical.append(cur.rstrip())
        cur = None
    if cur:
        logical.append(cur.rstrip())
    maps, curmap = {}, None
    for lg in logical:
        m = re.match(r"([A-Za-z0-9@#$_]*)\s+(DFHM[A-Z]{2})\s*(.*)$", lg)
        if not m:
            continue
        label, op, rest = m.group(1).upper(), m.group(2).upper(), m.group(3)
        kv = {}
        for item in bms_operands(rest):
            k, _, v = item.partition("=")
            kv[k.strip().upper()] = v.strip()
        if op == "DFHMDI":
            curmap = {"fields": []}
            maps[label] = curmap
        elif op == "DFHMDF" and curmap is not None:
            pos = re.findall(r"\d+", kv.get("POS", ""))
            try:
                length = int(kv.get("LENGTH", "0") or 0)
            except ValueError:
                length = 0
            if not pos or length <= 0:
                continue
            if len(pos) == 1:
                n1 = int(pos[0]) - 1
                row, col = n1 // 80 + 1, n1 % 80 + 1
            else:
                row, col = int(pos[0]), int(pos[1])
            attrs = [a.strip().upper() for a in kv.get("ATTRB", "(ASKIP,NORM)").strip("()").split(",") if a.strip()]
            init = kv.get("INITIAL", "")
            if len(init) >= 2 and init[0] == "'" and init[-1] == "'":
                init = init[1:-1]
            init = init.replace("''", "'").replace("&&", "&")
            curmap["fields"].append({"name": label, "row": row, "col": col, "len": length, "attrs": attrs,
                                     "color": kv.get("COLOR", "").upper(), "initial": init})
    _BMS_CACHE[path] = maps
    return maps

def find_mapset(mapname):
    for d in BMS_PATHS:
        if os.path.isdir(d):
            for f in sorted(os.listdir(d)):
                if f.lower().endswith(".bms") and mapname.upper() in parse_bms(os.path.join(d, f)):
                    return os.path.splitext(f)[0]
    return None

RT_CICS = r"""public sealed class CicsField {
    public string Name, Attr, Color, Initial;
    public int Row, Col, Len, OffO, OffI, OffL;
    public CicsField(string name, int row, int col, int len, string attr, string color, string initial, int offO, int offI, int offL) {
        Name = name; Row = row; Col = col; Len = len; Attr = attr; Color = color; Initial = initial;
        OffO = offO; OffI = offI; OffL = offL;
    }
    public bool Has(string t) {
        foreach (string x in Attr.Split(',')) if (x == t) return true;
        return false;
    }
    public bool Input { get { return Name.Length > 0 && OffI >= 0 && Has("UNPROT"); } }
}

public sealed class CicsReturn : Exception {
    public readonly string Trans, Comm;
    public CicsReturn(string trans, string comm) { Trans = trans; Comm = comm; }
}

public sealed class CicsXctl : Exception {
    public readonly string Prog, Comm;
    public CicsXctl(string prog, string comm) { Prog = prog; Comm = comm; }
}

public static class Cics {
    public static System.Collections.Generic.Dictionary<string, string> Files = new System.Collections.Generic.Dictionary<string, string>();
    public static System.Collections.Generic.Dictionary<string, int> KeyAt = new System.Collections.Generic.Dictionary<string, int>();
    static CicsField[] cur;
    static string[] shown, typed;
    static bool pending;
    static bool[] open, mdt;   // may the user type here / does the field send its value back
    public static System.Collections.Generic.Dictionary<string, Action<string, string>> Programs = new System.Collections.Generic.Dictionary<string, Action<string, string>>();
    public static System.Collections.Generic.Dictionary<string, string> Trans = new System.Collections.Generic.Dictionary<string, string>();
    static string pendAid = "'";
    static bool redirected = Console.IsInputRedirected;

    static Cics() {
        //@CICSFILES@
    }

    static ConsoleColor Col(string c) {
        switch (c) {
            case "BLUE": return ConsoleColor.Blue;
            case "RED": return ConsoleColor.Red;
            case "PINK": return ConsoleColor.Magenta;
            case "GREEN": return ConsoleColor.Green;
            case "TURQUOISE": return ConsoleColor.Cyan;
            case "YELLOW": return ConsoleColor.Yellow;
            case "NEUTRAL": return ConsoleColor.White;
        }
        return ConsoleColor.Gray;
    }

    static void Draw(char[][] g, ConsoleColor[][] c) {
        string bar = "+" + new string('-', 80) + "+";
        Console.WriteLine(bar);
        for (int r = 0; r < 24; r++) {
            Console.Write("|");
            int s = 0;
            while (s < 80) {
                int e = s;
                while (e < 80 && c[r][e] == c[r][s]) e++;
                Console.ForegroundColor = c[r][s];
                Console.Write(new string(g[r], s, e - s));
                s = e;
            }
            Console.ResetColor();
            Console.WriteLine("|");
        }
        Console.WriteLine(bar);
    }

    public static void SendMap(CobolRecord rec, CicsField[] f, bool erase) {
        cur = f;
        shown = new string[f.Length];
        typed = new string[f.Length];
        open = new bool[f.Length];
        mdt = new bool[f.Length];
        var g = new char[24][];
        var c = new ConsoleColor[24][];
        for (int r = 0; r < 24; r++) {
            g[r] = new string(' ', 80).ToCharArray();
            c[r] = new ConsoleColor[80];
            for (int k = 0; k < 80; k++) c[r][k] = ConsoleColor.Gray;
        }
        for (int i = 0; i < f.Length; i++) {
            CicsField x = f[i];
            if (x.Name.Length == 0 && x.Initial.Length == 0) continue;   // no name, no text: sends no characters, so it erases nothing
            string t = x.Initial;
            if (x.OffO >= 0) {
                string d = rec.Get(x.OffO, x.Len);
                if (d.Trim('\0').Length > 0) t = d;
            }
            t = t.Replace('\0', ' ');
            t = (t + new string(' ', x.Len)).Substring(0, x.Len);
            shown[i] = t;
            char a = x.OffL >= 0 ? rec.Buf[x.OffL + 2] : '\0';
            bool prot = "-/Y%018".IndexOf(a) >= 0, unprot = "AHI&J<(".IndexOf(a) >= 0;
            open[i] = x.Name.Length > 0 && x.OffI >= 0 && !prot && (unprot || x.Has("UNPROT"));
            mdt[i] = x.OffL >= 0 && (prot || unprot) ? "/AIJ(1".IndexOf(a) >= 0 : x.Has("FSET");
            string disp = t;
            if (x.Has("DRK")) disp = new string(' ', x.Len);
            else if (open[i] && t.Trim().Length == 0) disp = new string('_', x.Len);
            ConsoleColor cc = Col(x.Color);
            if (x.OffL >= 0) {
                int h = "1234567".IndexOf(rec.Buf[x.OffL + 3]);
                if (h >= 0) cc = Col(new[] { "BLUE", "RED", "PINK", "GREEN", "TURQUOISE", "YELLOW", "NEUTRAL" }[h]);
            }
            int r0 = x.Row - 1;
            if (r0 < 0 || r0 >= 24) continue;
            for (int k = 0; k < x.Len; k++) {
                int cx = x.Col + k;
                if (cx >= 80) break;
                g[r0][cx] = disp[k];
                c[r0][cx] = cc;
            }
        }
        Draw(g, c);
    }

    public static void SendText(string text, bool erase) {
        Console.WriteLine();
        Console.WriteLine(text.Replace('\0', ' ').TrimEnd());
    }

    static string Label(CicsField x) {
        string best = null;
        int bc = -1;
        foreach (CicsField y in cur)
            if (y.Name.Length == 0 && y.Row == x.Row && y.Col < x.Col && y.Col > bc && y.Initial.Trim().Length > 0) { best = y.Initial.Trim(); bc = y.Col; }
        return best != null ? best : x.Name;
    }

    static string ReadHidden() {
        if (redirected) return Console.ReadLine();
        var sb = new System.Text.StringBuilder();
        while (true) {
            ConsoleKeyInfo k = Console.ReadKey(true);
            if (k.Key == ConsoleKey.Enter) break;
            if (k.Key == ConsoleKey.Backspace) { if (sb.Length > 0) { sb.Length--; Console.Write("\b \b"); } continue; }
            if (k.KeyChar >= ' ') { sb.Append(k.KeyChar); Console.Write('*'); }
        }
        Console.WriteLine();
        return sb.ToString();
    }

    static string Aid(string k) {
        k = k.Trim().ToUpperInvariant();
        if (k.Length == 0 || k == "ENTER") return "'";
        if (k == "CLEAR") return "_";
        if (k == "PA1") return "%";
        if (k == "PA2") return ">";
        if (k == "PA3") return ",";
        string d = k.StartsWith("PF") ? k.Substring(2) : k.StartsWith("F") ? k.Substring(1) : "";
        int n;
        if (int.TryParse(d, out n)) {
            if (n >= 1 && n <= 21) return "123456789:#@ABCDEFGHI".Substring(n - 1, 1);
            if (n == 22) return "\u00A2";
            if (n == 23) return ".";
            if (n == 24) return "<";
        }
        Console.WriteLine("  (unknown key, using ENTER)");
        return "'";
    }

    static bool TerminalRead() {
        typed = new string[cur == null ? 0 : cur.Length];
        if (cur != null) {
            for (int i = 0; i < cur.Length; i++) {
                CicsField x = cur[i];
                string old = (shown[i] ?? "").TrimEnd(' ', '_', '\0');
                if (!open[i]) { if (mdt[i] && x.OffI >= 0 && old.Length > 0) typed[i] = old; continue; }
                Console.Write("  " + Label(x) + " [" + x.Len + "]" + (old.Length > 0 && !x.Has("DRK") ? " (" + old + ")" : "") + " > ");
                string v = x.Has("DRK") ? ReadHidden() : Console.ReadLine();
                if (v == null) { Console.WriteLine(); return false; }
                if (redirected) Console.WriteLine(x.Has("DRK") ? new string('*', v.Length) : v);
                if (v.Length > x.Len) v = v.Substring(0, x.Len);
                if (v.Length == 0 && mdt[i]) v = old;
                typed[i] = v.Length == 0 ? null : v;
            }
        }
        Console.Write("  Key (Enter, F1-F24, PA1-PA3, CLEAR) > ");
        string key = Console.ReadLine();
        if (key == null) { Console.WriteLine(); return false; }
        if (redirected) Console.WriteLine(key);
        pendAid = Aid(key);
        pending = true;
        return true;
    }

    public static int ReceiveMap(CobolRecord rec, CicsField[] f) {
        if (!pending) { if (!TerminalRead()) Environment.Exit(0); }
        pending = false;
        if (pendAid == "_" || pendAid == "%" || pendAid == ">" || pendAid == ",") return 36;
        for (int i = 0; i < f.Length; i++) {
            CicsField x = f[i];
            if (x.OffI < 0) continue;
            string v = (object.ReferenceEquals(f, cur) && typed != null && i < typed.Length) ? typed[i] : null;
            if (v == null) {
                rec.Set(x.OffI, x.Len, new string('\0', x.Len));
                if (x.OffL >= 0) rec.SetNum(x.OffL, 2, 0, true, "B", 0);
            } else {
                rec.Set(x.OffI, x.Len, v);
                if (x.OffL >= 0) rec.SetNum(x.OffL, 2, 0, true, "B", v.Length);
            }
        }
        return 0;
    }

    public static void Return(string trans, string comm) {
        throw new CicsReturn(trans != null && trans.Trim().Length > 0 ? trans.Trim() : null, comm);
    }

    public static void Xctl(string prog, string comm) {
        throw new CicsXctl(prog.Trim().ToUpperInvariant(), comm ?? "");
    }

    public static void Abend(int resp) {
        Console.Error.WriteLine("CICS error, response " + resp + " (the command has no RESP option)");
        Environment.Exit(1);
    }

    public static string Assign(string what) {
        switch (what) {
            case "APPLID": return "CARDDEMO";
            case "SYSID": return "CD01";
            case "USERID": return "CICSUSER";
        }
        return "";
    }

    static System.Collections.Generic.Dictionary<string, string> held = new System.Collections.Generic.Dictionary<string, string>();
    static System.Collections.Generic.Dictionary<string, string> undo = new System.Collections.Generic.Dictionary<string, string>();
    static string Copy(string path) => System.IO.Path.GetFileName(path) + ".cics.new";
    static string Live(string path) => System.IO.File.Exists(Copy(path)) ? Copy(path) : path;
    public static void Hold(string ds, string line) { held[ds.Trim().ToUpperInvariant()] = line; }
    public static void Rewrite(string ds, string rec, out int resp) {
        resp = 0;
        string key = ds.Trim().ToUpperInvariant(), path, old;
        if (!Files.TryGetValue(key, out path)) { resp = 12; return; }
        if (!held.TryGetValue(key, out old)) { resp = 16; return; }
        var all = System.IO.File.ReadAllLines(Live(path), System.Text.Encoding.Latin1);
        int i = Array.IndexOf(all, old);
        if (i < 0) { resp = 13; return; }
        string copy = Copy(path);
        if (!undo.ContainsKey(copy)) undo[copy] = System.IO.File.Exists(copy) ? System.IO.File.ReadAllText(copy, System.Text.Encoding.Latin1) : null;
        all[i] = rec;
        System.IO.File.WriteAllLines(copy, all, System.Text.Encoding.Latin1);
        held.Remove(key);
    }
    public static void Syncpoint(bool rollback) {
        if (rollback)
            foreach (var u in undo) {
                if (u.Value == null) System.IO.File.Delete(u.Key);
                else System.IO.File.WriteAllText(u.Key, u.Value, System.Text.Encoding.Latin1);
            }
        undo.Clear();
        held.Clear();
    }

    public static string Read(string ds, string rid, out int resp) {
        resp = 0;
        string path;
        if (!Files.TryGetValue(ds.Trim().ToUpperInvariant(), out path)) { resp = 12; return null; }
        path = Live(path);
        if (!System.IO.File.Exists(path)) { resp = 19; return null; }
        int kl = rid.Length;
        foreach (string ln in System.IO.File.ReadLines(path, System.Text.Encoding.Latin1))
            if (ln.PadRight(KeyAt.GetValueOrDefault(ds.Trim().ToUpperInvariant()) + kl).Substring(KeyAt.GetValueOrDefault(ds.Trim().ToUpperInvariant()), kl) == rid) return ln;
        resp = 13;
        return null;
    }

    public static void Drive(string prog) {
        string comm = "", aid = "'";
        while (true) {
            Syncpoint(false);
            if (!Programs.ContainsKey(prog)) {
                Console.WriteLine();
                Console.WriteLine("  [program " + prog + " is not in this build]");
                return;
            }
            try { Programs[prog](aid, comm); return; }
            catch (CicsXctl x) { prog = x.Prog; comm = x.Comm; }
            catch (CicsReturn r) {
                if (r.Trans == null) return;
                comm = r.Comm == null ? "" : r.Comm;
                if (!TerminalRead()) return;
                aid = pendAid;
                string next;
                if (Trans.TryGetValue(r.Trans, out next)) prog = next;
            }
        }
    }
}
"""

CICS_TRANSIDS = {"CC00": "COSGN00C", "CM00": "COMEN01C", "CA00": "COADM01C", "CAVW": "COACTVWC", "CAUP": "COACTUPC"}   # what CICS itself would have configured

def cics_runtime():
    lines = "".join('        Files["%s"] = @"%s";\n' % (k, v) for k, v in CICS_FILES.items())
    lines += "".join('        Trans["%s"] = "%s";\n' % (k, v) for k, v in CICS_TRANSIDS.items())
    lines += "".join('        KeyAt["%s"] = %d;\n' % kv for kv in CICS_KEY_AT.items())
    return RT_CICS.replace("        //@CICSFILES@\n", lines)