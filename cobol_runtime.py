# cobol_runtime.py
# The C# support code that every generated Hello.cs carries along.
# cobol_go_away.py pastes these four blocks at the end of its output.
# Edit the C# here. The translator itself stays in cobol_go_away.py.

RT_GOTO = r"""public sealed class GoToException : Exception {
    public readonly int Target;
    public GoToException(int target) { Target = target; }
}

"""

RT_RECORD = r"""public sealed class CobolRecord {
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

RT_HELPERS = r"""public static class CobolHelpers {
    public static string Justify(string s, int n) => s.Length >= n ? s.Substring(s.Length - n) : s.PadLeft(n);
    public static string Upper(string s) => (s ?? "").ToUpperInvariant();
    public static string Lower(string s) => (s ?? "").ToLowerInvariant();
    public static string TrimB(string s) => (s ?? "").Trim(' ');
    public static int Len(string s) => (s ?? "").Length;
    static decimal? NumParse(string s, bool money) {
        string num = money ? @"\$? *(?<n>\d{1,3}(,\d{3})+(\.\d*)?|\d+(\.\d*)?|\.\d+)" : @"(?<n>\d+(\.\d*)?|\.\d+)";
        var m = System.Text.RegularExpressions.Regex.Match(s ?? "", @"^ *(?<a>[+-])? *" + num + @" *(?<b>[+-]|CR|DB)? *$",
                                                           System.Text.RegularExpressions.RegexOptions.IgnoreCase);
        if (!m.Success || (m.Groups["a"].Success && m.Groups["b"].Success)) return null;
        if (!decimal.TryParse(m.Groups["n"].Value.Replace(",", ""), System.Globalization.NumberStyles.AllowDecimalPoint,
                              System.Globalization.CultureInfo.InvariantCulture, out decimal v)) return null;
        string sign = m.Groups["a"].Value + m.Groups["b"].Value.ToUpperInvariant();
        return sign == "-" || sign == "CR" || sign == "DB" ? -v : v;
    }
    public static int TestNumvalC(string s) => NumParse(s, true).HasValue ? 0 : 1;
    public static int TestNumval(string s) => NumParse(s, false).HasValue ? 0 : 1;
    public static decimal IntegerOfDate(string s) => DateTime.TryParseExact((s ?? "").Trim(), "yyyyMMdd", System.Globalization.CultureInfo.InvariantCulture,
        System.Globalization.DateTimeStyles.None, out var d) ? (d - new DateTime(1600, 12, 31)).Days : 0;
    public static decimal NumvalC(string s) => NumParse(s, true) ?? 0;
    public static decimal Numval(string s) => NumParse(s, false) ?? 0;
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
    public static (string text, int ptr, bool over) StringIntoP(string current, string[] parts, int ptr) {
        string joined = string.Concat(parts);
        current = current ?? "";
        int len = current.Length;
        if (len == 0) {
            if (ptr < 1) return (current, ptr, true);
            return (new string(' ', ptr - 1) + joined, ptr + joined.Length, false);
        }
        if (ptr < 1 || ptr > len + 1) return (current, ptr, true);
        int room = len - (ptr - 1);
        bool over = joined.Length > room;
        string put = over ? joined.Substring(0, room) : joined;
        string res = current.Substring(0, ptr - 1) + put + current.Substring(ptr - 1 + put.Length);
        return (res, ptr + put.Length, over);
    }
    public sealed class UnstringResult {
        public string[] data, delim;
        public int[] count;
        public int ptr, used;
        public bool over;
    }
    public static UnstringResult UnstringX(string src, string[] delims, bool[] alls, int receivers, int ptr) {
        src = src ?? "";
        var r = new UnstringResult();
        r.data = new string[receivers];
        r.delim = new string[receivers];
        r.count = new int[receivers];
        r.ptr = ptr;
        if (ptr < 1 || ptr > src.Length) { r.over = true; return r; }
        int pos = ptr - 1;
        while (r.used < receivers && pos < src.Length) {
            int best = -1, bi = -1;
            for (int q = 0; q < delims.Length; q++) {
                if (string.IsNullOrEmpty(delims[q])) continue;
                int k = src.IndexOf(delims[q], pos, StringComparison.Ordinal);
                if (k >= 0 && (best < 0 || k < best)) { best = k; bi = q; }
            }
            int i = r.used;
            if (best < 0) {
                r.data[i] = src.Substring(pos);
                r.count[i] = r.data[i].Length;
                r.delim[i] = "";
                pos = src.Length;
                r.used++;
                break;
            }
            r.data[i] = src.Substring(pos, best - pos);
            r.count[i] = r.data[i].Length;
            r.delim[i] = delims[bi];
            pos = best + delims[bi].Length;
            if (alls[bi]) {
                while (pos + delims[bi].Length <= src.Length &&
                       string.CompareOrdinal(src, pos, delims[bi], 0, delims[bi].Length) == 0)
                    pos += delims[bi].Length;
            }
            r.used++;
        }
        r.over = pos < src.Length;
        r.ptr = pos + 1;
        return r;
    }
    public static string StringInto(string current, string[] parts) {
        string joined = string.Concat(parts);
        current = current ?? "";
        if (current.Length == 0) return joined;
        if (joined.Length >= current.Length) return joined.Substring(0, current.Length);
        return joined + current.Substring(joined.Length);
    }
    public static decimal Mod(decimal a, decimal b) => b == 0 ? 0 : a - b * Math.Floor(a / b);
    public static void LoadParm(CobolRecord rec) {
        string t = System.IO.File.Exists("parm.txt") ? System.IO.File.ReadAllText("parm.txt").Trim() : "";
        int n = Math.Min(t.Length, rec.Buf.Length - 2);
        rec.SetNum(0, 2, 0, true, "B", n);
        rec.Set(2, n, t.Substring(0, n));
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

RT_FILE = r"""public sealed class CobolFile {
    System.IO.StreamWriter w;
    System.IO.StreamReader r;
    bool eof;
    bool lineOpen;   // a record was written without its line break yet (AFTER ADVANCING)
    readonly bool lines, trim;
    public CobolFile(bool lines, bool trim) { this.lines = lines; this.trim = trim; }
    System.Collections.Generic.Dictionary<string, string> idx;   // INDEXED + ACCESS RANDOM files: loaded whole, looked up by key
    int keyOff = -1, keyLen;
    bool io;
    string ioPath;
    public CobolFile(bool lines, bool trim, int keyOff, int keyLen) : this(lines, trim) { this.keyOff = keyOff; this.keyLen = keyLen; }
    int altOff = -1, altLen;
    System.Collections.Generic.Dictionary<string, string> idxAlt = new System.Collections.Generic.Dictionary<string, string>();
    public CobolFile(bool lines, bool trim, int keyOff, int keyLen, int altOff, int altLen) : this(lines, trim, keyOff, keyLen) { this.altOff = altOff; this.altLen = altLen; }
    public string Open(string path, bool extend) {
        if (w != null || r != null) return "41";
        try { w = new System.IO.StreamWriter(path, extend, System.Text.Encoding.Latin1); w.AutoFlush = true; return "00"; }
        catch (Exception) { return "30"; }
    }
    public string OpenInput(string path) {
        if (w != null || r != null) return "41";
        if (!System.IO.File.Exists(path)) return "35";
        try {
            r = new System.IO.StreamReader(path, System.Text.Encoding.Latin1); eof = false;
            if (keyOff >= 0) {
                idx = new System.Collections.Generic.Dictionary<string, string>();
                foreach (var ln in System.IO.File.ReadAllLines(path, System.Text.Encoding.Latin1)) {
                    string k = ln.PadRight(keyOff + keyLen).Substring(keyOff, keyLen);
                    if (!idx.ContainsKey(k)) idx[k] = ln;
                    if (altOff >= 0) { string a = ln.PadRight(altOff + altLen).Substring(altOff, altLen); if (!idxAlt.ContainsKey(a)) idxAlt[a] = ln; }
                }
            }
            return "00";
        }
        catch (Exception) { return "30"; }
    }
    public string Read(CobolRecord rec, int size) {
        if (idx != null && r != null) {
            string k = rec.Get(keyOff, keyLen), v;
            if (!idx.TryGetValue(k, out v)) return "23";
            rec.Set(0, size, v);
            return "00";
        }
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
    public string Write(string rec) { return WriteAdv(rec, 0, 0); }
    // mode: 0 plain, 1 AFTER n lines, 2 BEFORE n lines, 3 AFTER PAGE, 4 BEFORE PAGE
    public string WriteAdv(string rec, int mode, int n) {
        if (io) return WriteIO(rec);
        if (w == null) return "48";
        if (!lines) { w.Write(rec); return "00"; }
        string t = trim ? rec.TrimEnd(' ') : rec;
        if (mode == 1) {
            int nl = lineOpen ? n : n - 1;
            for (int i = 0; i < nl; i++) w.WriteLine();
            w.Write(t); lineOpen = true;
            return "00";
        }
        if (lineOpen) w.WriteLine();
        if (mode == 3) { w.Write('\f'); w.Write(t); lineOpen = true; return "00"; }
        w.WriteLine(t);
        if (mode == 2) for (int i = 1; i < n; i++) w.WriteLine();
        if (mode == 4) w.Write('\f');
        lineOpen = false;
        return "00";
    }
    public string Close() {
        if (w == null && r == null) return "42";
        if (w != null && lineOpen) w.WriteLine();
        lineOpen = false;
        if (io) { SaveIO(); io = false; }
        w?.Dispose(); r?.Dispose(); w = null; r = null;
        return "00";
    }
    public string OpenIO(string path) {
        string s = OpenInput(path);
        if (s == "00") { io = true; ioPath = path; }
        return s;
    }
    public string WriteIO(string rec) {
        string k = rec.PadRight(keyOff + keyLen).Substring(keyOff, keyLen);
        if (idx.ContainsKey(k)) return "22";
        idx[k] = rec;
        return "00";
    }
    public string Rewrite(string rec) {
        if (!io) return "49";
        string k = rec.PadRight(keyOff + keyLen).Substring(keyOff, keyLen);
        if (!idx.ContainsKey(k)) return "23";
        idx[k] = rec;
        return "00";
    }
    void SaveIO() {
        var keys = new System.Collections.Generic.List<string>(idx.Keys);
        keys.Sort(StringComparer.Ordinal);
        using (var sw = new System.IO.StreamWriter(System.IO.Path.GetFileName(ioPath) + ".new", false, System.Text.Encoding.Latin1))
            foreach (var k in keys) sw.WriteLine(trim ? idx[k].TrimEnd(' ') : idx[k]);
    }
    public string ReadAlt(CobolRecord rec, int size) {
        if (idx == null || r == null) return "47";
        string v;
        if (!idxAlt.TryGetValue(rec.Get(altOff, altLen), out v)) return "23";
        rec.Set(0, size, v);
        return "00";
    }
    public static void Must(string status) {
        if (status != "00") { Console.Error.WriteLine("File error, status " + status); Environment.Exit(1); }
    }
}
"""

RT_NUMARRAY = r"""public sealed class NumArray {
    readonly CobolRecord rec;
    readonly int off, stride, count, len, dec;
    readonly bool sg;
    readonly string kind;
    public NumArray(CobolRecord rec, int off, int stride, int count, int len, int dec, bool sg, string kind) {
        this.rec = rec; this.off = off; this.stride = stride; this.count = count;
        this.len = len; this.dec = dec; this.sg = sg; this.kind = kind;
    }
    public int Length => count;
    int At(int i) {
        if (i < 0 || i >= count) {
            Console.Error.WriteLine("Subscript out of range: " + (i + 1) + " (table has " + count + ")");
            Environment.Exit(1);
        }
        return off + i * stride;
    }
    public decimal this[int i] {
        get { return rec.GetNum(At(i), len, dec, sg, kind); }
        set { rec.SetNum(At(i), len, dec, sg, kind, value); }
    }
    public void Clear() { Fill(0M); }
    public void Fill(decimal v) {
        for (int i = 0; i < count; i++) rec.SetNum(off + i * stride, len, dec, sg, kind, v);
    }
}

"""

RT_TEXTARRAY = r"""public sealed class TextArray {
    readonly CobolRecord rec;
    readonly int off, stride, count, len;
    public TextArray(CobolRecord rec, int off, int stride, int count, int len) {
        this.rec = rec; this.off = off; this.stride = stride; this.count = count; this.len = len;
    }
    public int Length => count;
    int At(int i) {
        if (i < 0 || i >= count) {
            Console.Error.WriteLine("Subscript out of range: " + (i + 1) + " (table has " + count + ")");
            Environment.Exit(1);
        }
        return off + i * stride;
    }
    public string this[int i] {
        get { return rec.Get(At(i), len); }
        set { rec.Set(At(i), len, value); }
    }
    public void Clear() { Fill(" "); }
    public void Fill(string v) {
        for (int i = 0; i < count; i++) rec.Set(off + i * stride, len, v);
    }
}

"""
