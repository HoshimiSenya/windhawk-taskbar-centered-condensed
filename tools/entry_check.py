"""Parse SYMBOL_HOOK arrays in the assembled mod and report, per entry:
signatures (alternatives), whether the entry is optional, and whether any
alternative resolves in the live PDB symbol pool.
"""
import ctypes
import os
import re
import sys
from ctypes import wintypes

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rawscan import scan  # noqa: E402

dbghelp = ctypes.WinDLL("dbghelp.dll")
_f = dbghelp.UnDecorateSymbolName
_f.argtypes = [ctypes.c_char_p, ctypes.c_char_p, wintypes.DWORD, wintypes.DWORD]
_f.restype = wintypes.DWORD

MOD = "windhawk-taskbar-centered-condensed/assembled-mod.cpp"
PDBS = {
    "taskbar.dll": "symbols/Taskbar.pdb",
    "Taskbar.View.dll": "symbols/Taskbar.View.pdb",
    "SearchUx.UI.dll": "symbols/SearchUx.UI.pdb",
    "StartDocked.dll": "symbols/StartDocked.pdb",
    "SystemTray.dll": "symbols/SystemTray.pdb",
}

_cache = {}


def undecorate(m):
    if m in _cache:
        return _cache[m]
    buf = ctypes.create_string_buffer(16384)
    n = _f(m.encode("ascii", "replace"), buf, len(buf), 0)
    v = buf.value.decode("utf-8", "replace") if n else None
    _cache[m] = v
    return v


def norm(s):
    s = s.replace("__ptr64", " ")
    s = re.sub(r"\s+", " ", s.strip())
    s = re.sub(r"\s+([,)\[\]>])", r"\1", s)
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"<\s+", "<", s)
    return re.sub(r"\s+", " ", s).strip()


def build_pool():
    pool = {}
    for dll, pdb in PDBS.items():
        if not os.path.exists(pdb):
            continue
        for n in scan(pdb):
            if n.startswith("?"):
                u = undecorate(n)
                if u:
                    pool.setdefault(norm(u), dll)
    return pool


def parse_entries():
    text = open(MOD, encoding="utf-8").read()
    entries = []
    for arr in re.finditer(r"SYMBOL_HOOK\s+(\w+)\[\]\s*=[^{]*\{(.*?)\n    \};", text, re.S):
        arr_name, body = arr.group(1), arr.group(2)
        base = arr.start(2)
        # each entry is a brace group at depth 1 ending with '},'
        depth = 0
        start = None
        i = 0
        while i < len(body):
            ch = body[i]
            if ch == "{":
                if depth == 0:
                    start = i
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0 and start is not None:
                    chunk = body[start:i + 1]
                    # consume trailing comma
                    entries.append((arr_name, norm_ws(chunk), base + start))
                    start = None
            i += 1
    return entries


def norm_ws(s):
    return re.sub(r"\s+", " ", s).strip()


def main():
    pool = build_pool()
    print("pool: %d signatures\n" % len(pool))

    text = open(MOD, encoding="utf-8").read()
    lines = text.splitlines()

    hard_fail = []
    entries = parse_entries()
    for arr_name, chunk, pos in entries:
        sigs = [s.strip() for s in re.findall(r'LR"\((.*?)\)"', chunk, re.S)]
        sigs = [s for s in sigs if "::" in s or "vftable" in s]
        if not sigs:
            continue
        optional = bool(re.search(r",\s*true\s*[,}]", chunk)) or \
            bool(re.search(r"\n\s*true\s*,", chunk))
        line_no = text[:pos].count("\n") + 1
        resolved = [s for s in sigs if norm(s) in pool]
        if resolved:
            continue
        # unresolved
        label = "[optional]" if optional else "[REQUIRED]"
        print("%s line %-5d %-22s %s" % (label, line_no, arr_name, norm(sigs[0])[:120]))
        for extra in sigs[1:]:
            print("%22s   alt: %s" % ("", norm(extra)[:120]))
        if not optional:
            hard_fail.append((line_no, arr_name, sigs))

    print("\n%d unresolved entries, %d of them REQUIRED (hard failure)" %
          (len(entries), len(hard_fail)))
    print("\n--- REQUIRED unresolved ---")
    for ln, arr, sigs in hard_fail:
        print(" line %-5d %-22s %s" % (ln, arr, norm(sigs[0])[:130]))


if __name__ == "__main__":
    main()
