#nullable disable
#pragma warning disable CS0162, IL2026, IL3050, CS0252
using System;

public class CobolProgram {
    // --- Record layouts: @offset len bytes (calculated from the DATA DIVISION) ---
    //   01 WS-STATUS  @0 len 3
    //   01 WS-NAME  @0 len 8

    // --- Record buffers: one per 01-level record (REDEFINES shares the same buffer) ---
    public static CobolRecord REC_WS_STATUS = new CobolRecord(3);
    public static CobolRecord REC_WS_NAME = new CobolRecord(8);

    // --- Variables ---
        public static string WS_STATUS { get => REC_WS_STATUS.Get(0, 3); set => REC_WS_STATUS.Set(0, 3, value); }
        public static string WS_NAME { get => REC_WS_NAME.Get(0, 8); set => REC_WS_NAME.Set(0, 8, value); }

    // --- Auto-declared unknowns (dynamic stub) ---
        public static dynamic SPACES = null;

    public static void MAIN() {
            WS_STATUS = "A";
            if (WS_STATUS == "A  ") {
            Console.WriteLine("STATUS IS A");
            }
            if (WS_STATUS != "B  ") {
            Console.WriteLine("STATUS NOT B");
            }
            WS_NAME = " ";
            if (WS_NAME == "        ") {
            Console.WriteLine("NAME BLANK");
            }
            WS_NAME = "BOB";
            if (WS_NAME == "BOB     ") {
            Console.WriteLine("NAME IS BOB");
            }
            Environment.Exit(0);
    }

    public static void Main() {
        MAIN();
    }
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
