# run_tests.py - translate + run every .cbl in this folder and compare with the saved snapshot in .\expected
#   python run_tests.py --bless      save the current results as the snapshots (run once, then after a CHANGE you approve)
#   python run_tests.py              compare everything with the snapshots
#   python run_tests.py comp copy1   only these tests
import difflib, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXPECTED = os.path.join(HERE, "expected")
SKIP = {"hello.cbl"}      # CBACT01C: skipped on purpose (you said to assume it passes)
TIMEOUT = 180             # seconds per step

def run(cmd):
    env = dict(os.environ, PYTHONIOENCODING="utf-8", DOTNET_NOLOGO="1", DOTNET_CLI_TELEMETRY_OPTOUT="1")
    p = subprocess.run(cmd, cwd=HERE, input="", capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=TIMEOUT, env=env)
    return p.returncode, p.stdout.replace("\r\n", "\n"), p.stderr.replace("\r\n", "\n")

def snapshot(cbl):
    try:
        code, so, se = run([sys.executable, "cobol_go_away.py", cbl])
    except subprocess.TimeoutExpired:
        return "TRANSLATOR TIMED OUT"
    if code != 0:
        return "TRANSLATOR CRASHED\n" + (se or so)[-1200:]
    tail = so[so.rfind("--- SUCCESS"):]
    keep = [ln.strip() for ln in tail.splitlines()
            if "not translated" in ln or ln.startswith("WARNING:") or ln.startswith("   //")]
    try:
        code, so, se = run(["dotnet", "run", "Hello.cs"])
    except subprocess.TimeoutExpired:
        return "\n".join(keep) + "\nRUN TIMED OUT"
    text = "\n".join(keep) + "\nEXIT CODE: " + str(code) + "\n----- output -----\n" + so.rstrip("\n")
    if se.strip():
        text += "\n----- stderr -----\n" + se.rstrip("\n")
    return text

def digest(text):
    m = re.search(r"(\d+) statement\(s\) not translated", text)
    ex = re.search(r"EXIT CODE: (-?\d+)", text)
    out = text.split("----- output -----\n", 1)[1] if "----- output -----\n" in text else ""
    lines = out.splitlines()
    first = lines[0][:40] if lines else ""
    return f"TODOs={m.group(1) if m else '?'}  exit={ex.group(1) if ex else '?'}  lines={len(lines)}  first=[{first}]"

def main():
    args = sys.argv[1:]
    bless = "--bless" in args
    names = [a.lower() for a in args if not a.startswith("--")]
    names = [n[:-4] if n.endswith(".cbl") else n for n in names]
    os.makedirs(EXPECTED, exist_ok=True)
    tests = sorted(f for f in os.listdir(HERE) if f.lower().endswith(".cbl") and f not in SKIP)
    if names:
        tests = [t for t in tests if t[:-4].lower() in names]
    ok = diff = new = saved = 0
    for t in tests:
        name = t[:-4]
        print(f"{name:<14}", end="", flush=True)
        text = snapshot(t).rstrip("\n")
        path = os.path.join(EXPECTED, name + ".txt")
        if bless:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text + "\n")
            saved += 1
            print("saved  " + digest(text))
            continue
        if not os.path.exists(path):
            new += 1
            print("NEW (no snapshot yet: run with --bless)")
            continue
        with open(path, encoding="utf-8") as f:
            old = f.read().rstrip("\n")
        if old == text:
            ok += 1
            print("ok")
        else:
            diff += 1
            print("DIFF")
            for ln in list(difflib.unified_diff(old.splitlines(), text.splitlines(), "expected", "now", lineterm="", n=0))[:14]:
                print("    " + ln)
    print()
    print(f"{saved} saved" if bless else f"{ok} ok, {diff} DIFF, {new} new")
    sys.exit(1 if diff else 0)

main()