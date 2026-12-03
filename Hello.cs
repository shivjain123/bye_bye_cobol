#nullable disable
#pragma warning disable CS0162, IL2026, IL3050, CS0252
using System;

public class CobolProgram {
    // --- Record layouts: @offset len bytes (calculated from the DATA DIVISION) ---
    //   01 REPREC  @0 len 119
    //     05 ACCT-NO-O  @0 len 8
    //     05 ACCT-LIMIT-O  @8 len 13
    //     05 ACCT-BALANCE-O  @21 len 13
    //     05 ACCT-LASTN-O  @34 len 20
    //     05 ACCT-FIRSTN-O  @54 len 15
    //     05 ACCT-COMMENT-O  @69 len 50
    //   01 ERROR-MESSAGE  @0 len 1322
    //     02 ERROR-LEN  @0 len 2
    //     02 ERROR-TEXT  @2 len 1320 OCCURS 10 (x132)
    //   01 ERROR-TEXT-LEN  @0 len 4
    //   01 ERROR-TEXT-HBOUND  @0 len 4
    //   01 UD-ERROR-MESSAGE  @0 len 80
    //   01 CUSTOMER-RECORD  @0 len 170
    //     02 ACCT-NO  @0 len 8
    //     02 ACCT-LIMIT  @8 len 5
    //     02 ACCT-BALANCE  @13 len 5
    //     02 ACCT-LASTN  @18 len 20
    //     02 ACCT-FIRSTN  @38 len 15
    //     02 ACCT-ADDR1  @53 len 25
    //     02 ACCT-ADDR2  @78 len 20
    //     02 ACCT-ADDR3  @98 len 15
    //     02 ACCT-RSRVD  @113 len 7
    //     02 ACCT-COMMENT  @120 len 50

    // --- Record buffers: one per 01-level record (REDEFINES shares the same buffer) ---
    public static CobolRecord REC_REPREC = new CobolRecord(119);
    public static CobolRecord REC_ERROR_MESSAGE = new CobolRecord(1322);
    public static CobolRecord REC_ERROR_TEXT_LEN = new CobolRecord(4);
    public static CobolRecord REC_ERROR_TEXT_HBOUND = new CobolRecord(4);
    public static CobolRecord REC_UD_ERROR_MESSAGE = new CobolRecord(80);
    public static CobolRecord REC_CUSTOMER_RECORD = new CobolRecord(170);

    // --- Variables ---
        public static string REPREC { get => REC_REPREC.Get(0, 119); set => REC_REPREC.Set(0, 119, value); }
        public static string ACCT_NO_O { get => REC_REPREC.Get(0, 8); set => REC_REPREC.Set(0, 8, value); }
        public static string ACCT_LIMIT_O { get => REC_REPREC.Get(8, 13); set => REC_REPREC.Set(8, 13, value); }
        public static string ACCT_BALANCE_O { get => REC_REPREC.Get(21, 13); set => REC_REPREC.Set(21, 13, value); }
        public static string ACCT_LASTN_O { get => REC_REPREC.Get(34, 20); set => REC_REPREC.Set(34, 20, value); }
        public static string ACCT_FIRSTN_O { get => REC_REPREC.Get(54, 15); set => REC_REPREC.Set(54, 15, value); }
        public static string ACCT_COMMENT_O { get => REC_REPREC.Get(69, 50); set => REC_REPREC.Set(69, 50, value); }
        public static string ERROR_MESSAGE { get => REC_ERROR_MESSAGE.Get(0, 1322); set => REC_ERROR_MESSAGE.Set(0, 1322, value); }
        public static int ERROR_LEN = +1320;
        public static string[] ERROR_TEXT = new string[10];
        public static int ERROR_TEXT_LEN = +132;
        public static int ERROR_TEXT_HBOUND = +10;
        public static string UD_ERROR_MESSAGE = new string(' ', 80);
        public static string CUSTOMER_RECORD { get => REC_CUSTOMER_RECORD.Get(0, 170); set => REC_CUSTOMER_RECORD.Set(0, 170, value); }
        public static string ACCT_NO { get => REC_CUSTOMER_RECORD.Get(0, 8); set => REC_CUSTOMER_RECORD.Set(0, 8, value); }
        public static decimal ACCT_LIMIT;
        public static decimal ACCT_BALANCE;
        public static string ACCT_LASTN { get => REC_CUSTOMER_RECORD.Get(18, 20); set => REC_CUSTOMER_RECORD.Set(18, 20, value); }
        public static string ACCT_FIRSTN { get => REC_CUSTOMER_RECORD.Get(38, 15); set => REC_CUSTOMER_RECORD.Set(38, 15, value); }
        public static string ACCT_ADDR1 { get => REC_CUSTOMER_RECORD.Get(53, 25); set => REC_CUSTOMER_RECORD.Set(53, 25, value); }
        public static string ACCT_ADDR2 { get => REC_CUSTOMER_RECORD.Get(78, 20); set => REC_CUSTOMER_RECORD.Set(78, 20, value); }
        public static string ACCT_ADDR3 { get => REC_CUSTOMER_RECORD.Get(98, 15); set => REC_CUSTOMER_RECORD.Set(98, 15, value); }
        public static string ACCT_RSRVD { get => REC_CUSTOMER_RECORD.Get(113, 7); set => REC_CUSTOMER_RECORD.Set(113, 7, value); }
        public static string ACCT_COMMENT { get => REC_CUSTOMER_RECORD.Get(120, 50); set => REC_CUSTOMER_RECORD.Set(120, 50, value); }

    // --- Table indexes (INDEXED BY) ---
        public static int ERROR_INDEX;

    // --- Auto-declared unknowns (dynamic stub) ---
        public static dynamic ADVANCING = null;
        public static dynamic AFTER = null;
        public static dynamic LINES = null;
        public static dynamic REPOUT = null;
        public static dynamic RETURN_CODE = null;
        public static dynamic SQLCA = null;
        public static dynamic SQLCODE = null;

    public static void PROG_START() {
            // TODO: OPEN OUTPUT REPOUT.
            LIST_ALL();
    }

    public static void PROG_END() {
            // TODO: CLOSE REPOUT.
            Environment.Exit(0);
    }

    public static void LIST_ALL() {
            // TODO (not translated): EXEC SQL OPEN CUR1 END-EXEC.
            if (SQLCODE != 0) {
            UD_ERROR_MESSAGE = "OPEN CUR1";
            SQL_ERROR_HANDLING();
            }
            // TODO (not translated): EXEC SQL FETCH CUR1 INTO :CUSTOMER-RECORD END-EXEC.
            while (!(SQLCODE != 0)) {
            PRINT_AND_GET1();
            }
            if (SQLCODE != 100) {
            UD_ERROR_MESSAGE = "FETCH CUR1";
            SQL_ERROR_HANDLING();
            }
            // TODO (not translated): EXEC SQL CLOSE CUR1   END-EXEC.
            if (SQLCODE != 0) {
            UD_ERROR_MESSAGE = "CLOSE CUR1";
            SQL_ERROR_HANDLING();
            }
    }

    public static void PRINT_AND_GET1() {
            PRINT_A_LINE();
            // TODO (not translated): EXEC SQL FETCH CUR1 INTO :CUSTOMER-RECORD END-EXEC.
    }

    public static void PRINT_A_LINE() {
            ACCT_NO_O = ACCT_NO;
            ACCT_LIMIT_O = CobolHelpers.Edit((decimal)(ACCT_LIMIT), "$$,$$$,$$9.99");
            ACCT_BALANCE_O = CobolHelpers.Edit((decimal)(ACCT_BALANCE), "$$,$$$,$$9.99");
            ACCT_LASTN_O = ACCT_LASTN;
            ACCT_FIRSTN_O = ACCT_FIRSTN;
            ACCT_COMMENT_O = ACCT_COMMENT;
            // TODO: WRITE REPREC AFTER ADVANCING 2 LINES.
    }

    public static void SQL_ERROR_HANDLING() {
            Console.WriteLine("ERROR AT " + CobolHelpers.Trim(CobolHelpers.CobolStr(UD_ERROR_MESSAGE), "T", ""));
            // TODO: CALL 'DSNTIAR' USING SQLCA ERROR-MESSAGE ERROR-TEXT-LEN.
            for (ERROR_INDEX = 1; !(ERROR_INDEX > ERROR_TEXT_HBOUND || ERROR_TEXT[(ERROR_INDEX) - 1] == " "); ERROR_INDEX += 1) {
            Console.WriteLine(CobolHelpers.Trim(CobolHelpers.CobolStr(ERROR_TEXT[(ERROR_INDEX) - 1]), "T", ""));
            }
            if (SQLCODE != 0 && SQLCODE != 100) {
            RETURN_CODE = 1000;
            Environment.Exit(0);
            }
    }

    public static readonly Action[] PARAS = new Action[] { PROG_START, PROG_END, LIST_ALL, PRINT_AND_GET1, PRINT_A_LINE, SQL_ERROR_HANDLING };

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
