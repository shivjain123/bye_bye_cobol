#nullable disable
#pragma warning disable CS0162, IL2026, IL3050, CS0252
using System;

public class CobolProgram {
    // --- Record layouts: @offset len bytes (calculated from the DATA DIVISION) ---
    //   01 WS-REC  @0 len 16
    //     05 WS-A  @0 len 4
    //     05 WS-B  @4 len 3
    //     05 WS-C  @7 len 5
    //     05 WS-NAME  @12 len 4
    //   01 WS-RAW  @0 len 16 REDEFINES WS-REC
    //   01 WS-COPY  @0 len 16
    //   01 WS-X  @0 len 4
    //   01 WS-SGN  @0 len 3
    //   01 WS-SGN-RAW  @0 len 3 REDEFINES WS-SGN
    //   01 WS-V  @0 len 3
    //   01 WS-NV  @0 len 3
    //   01 WS-NV-RAW  @0 len 3 REDEFINES WS-NV

    // --- Record buffers: one per 01-level record (REDEFINES shares the same buffer) ---
    public static CobolRecord REC_WS_REC = new CobolRecord(16);
    public static CobolRecord REC_WS_RAW = REC_WS_REC;
    public static CobolRecord REC_WS_COPY = new CobolRecord(16);
    public static CobolRecord REC_WS_X = new CobolRecord(4);
    public static CobolRecord REC_WS_SGN = new CobolRecord(3);
    public static CobolRecord REC_WS_SGN_RAW = REC_WS_SGN;
    public static CobolRecord REC_WS_V = new CobolRecord(3);
    public static CobolRecord REC_WS_NV = new CobolRecord(3);
    public static CobolRecord REC_WS_NV_RAW = REC_WS_NV;

    // --- Variables ---
        public static string WS_REC { get => REC_WS_REC.Get(0, 16); set => REC_WS_REC.Set(0, 16, value); }
        public static int WS_A { get => (int)REC_WS_REC.GetNum(0, 4, 0, false, "D"); set => REC_WS_REC.SetNum(0, 4, 0, false, "D", value); }
        public static int WS_B { get => (int)REC_WS_REC.GetNum(4, 3, 0, true, "D"); set => REC_WS_REC.SetNum(4, 3, 0, true, "D", value); }
        public static decimal WS_C { get => REC_WS_REC.GetNum(7, 5, 2, false, "D"); set => REC_WS_REC.SetNum(7, 5, 2, false, "D", value); }
        public static string WS_NAME { get => REC_WS_REC.Get(12, 4); set => REC_WS_REC.Set(12, 4, value); }
        public static string WS_RAW { get => REC_WS_RAW.Get(0, 16); set => REC_WS_RAW.Set(0, 16, value); }
        public static string WS_COPY { get => REC_WS_COPY.Get(0, 16); set => REC_WS_COPY.Set(0, 16, value); }
        public static int WS_X { get => (int)REC_WS_X.GetNum(0, 4, 0, false, "D"); set => REC_WS_X.SetNum(0, 4, 0, false, "D", value); }
        public static int WS_SGN { get => (int)REC_WS_SGN.GetNum(0, 3, 0, true, "D"); set => REC_WS_SGN.SetNum(0, 3, 0, true, "D", value); }
        public static string WS_SGN_RAW { get => REC_WS_SGN_RAW.Get(0, 3); set => REC_WS_SGN_RAW.Set(0, 3, value); }
        public static int WS_V { get => (int)REC_WS_V.GetNum(0, 3, 0, false, "D"); set => REC_WS_V.SetNum(0, 3, 0, false, "D", value); }
        public static int WS_NV { get => (int)REC_WS_NV.GetNum(0, 3, 0, true, "D"); set => REC_WS_NV.SetNum(0, 3, 0, true, "D", value); }
        public static string WS_NV_RAW { get => REC_WS_NV_RAW.Get(0, 3); set => REC_WS_NV_RAW.Set(0, 3, value); }

    // --- Initial values of COMP / COMP-3 fields (they live inside the record buffers) ---
    static CobolProgram() {
        WS_A = 0;
        WS_B = 0;
        WS_C = 0;
        WS_X = 0;
        WS_SGN = 0;
        WS_V = 7;
        WS_NV = -12;
    }

    public static void MAIN_PARA() {
            WS_A = (int)CobolHelpers.Fit(123, 4, 0);
            WS_B = (int)CobolHelpers.FitS(-45, 3, 0);
            WS_C = CobolHelpers.Fit(678.9M, 3, 2);
            WS_NAME = "ABCD";
            Console.WriteLine("A=[" + CobolHelpers.CobolStr(WS_RAW) + "]");
            WS_COPY = WS_RAW;
            WS_A = (int)CobolHelpers.Fit(0, 4, 0);
            WS_B = (int)CobolHelpers.FitS(0, 3, 0);
            WS_C = CobolHelpers.Fit(0, 3, 2);
            WS_RAW = WS_COPY;
            WS_X = (int)CobolHelpers.Fit(WS_A, 4, 0);
            Console.WriteLine("B=[" + CobolHelpers.FmtNum(WS_X, 4, 0) + "]");
            WS_SGN = (int)CobolHelpers.FitS(WS_B, 3, 0);
            Console.WriteLine("C=[" + CobolHelpers.CobolStr(WS_SGN_RAW) + "]");
            if (WS_B < 0) {
            Console.WriteLine("D NEGATIVE");
            }
            WS_X = (int)CobolHelpers.Fit((decimal)(WS_X) + ((decimal)(1)), 4, 0);
            Console.WriteLine("E=[" + CobolHelpers.FmtNum(WS_X, 4, 0) + "]");
            WS_SGN = (int)CobolHelpers.FitS(45, 3, 0);
            Console.WriteLine("F=[" + CobolHelpers.CobolStr(WS_SGN_RAW) + "]");
            Console.WriteLine("G=[" + CobolHelpers.FmtNum(WS_V, 3, 0) + "] H=[" + CobolHelpers.CobolStr(WS_NV_RAW) + "]");
            REC_WS_REC.Set(0, 16, "");
            WS_A = 0;
            WS_B = 0;
            WS_C = 0;
            Console.WriteLine("I=[" + CobolHelpers.CobolStr(WS_RAW) + "]");
            Environment.Exit(0);
    }

    public static readonly Action[] PARAS = new Action[] { MAIN_PARA };

    public static void Run(int from, int to) {
        int i = from;
        while (i <= to) {
            try { PARAS[i](); i++; }
            catch (GoToException g) {
                if (g.Target < from || g.Target > to) throw;
                i = g.Target;
            }
        }
    }

    public static void Main() {
        if (PARAS.Length > 0) Run(0, PARAS.Length - 1);
    }
}

public sealed class GoToException : Exception {
    public readonly int Target;
    public GoToException(int target) { Target = target; }
}

public sealed class CobolRecord {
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
    public void Set(int off, int len, string s) {
        s = s ?? "";
        for (int i = 0; i < len; i++) Buf[off + i] = i < s.Length ? s[i] : ' ';
    }
}

public static class CobolHelpers {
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
