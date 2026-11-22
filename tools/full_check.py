"""Full check: every LR"(...)" signature string in the assembled mod vs the live PDBs.

Windhawk matches the undecorated signature text, so we undecorate each PDB symbol
with dbghelp (which is what the engine does) and compare normalized strings.
"""
import ctypes
import os
import re
import struct
import subprocess
import sys
from ctypes import wintypes

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

dbghelp = ctypes.WinDLL("dbghelp.dll")
_f = dbghelp.UnDecorateSymbolName
_f.argtypes = [ctypes.c_char_p, ctypes.c_char_p, wintypes.DWORD, wintypes.DWORD]
_f.restype = wintypes.DWORD


def undecorate(mangled, flags=0):
    buf = ctypes.create_string_buffer(16384)
    n = _f(mangled.encode(), buf, len(buf), flags)
    if not n:
        return None
    return buf.value.decode("utf-8", "replace")


def norm(s):
    s = s.replace("__ptr64", " ")
    s = re.sub(r"\s+", " ", s.strip())
    # remove spaces that only exist because __ptr64 was stripped
    s = re.sub(r"\s+([,)\[\]>])", r"\1", s)
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"<\s+", "<", s)
    s = re.sub(r"&\s+", "&", s)
    s = re.sub(r"\s+\*", " *", s)
    return s.strip()


MOD = "windhawk-taskbar-centered-condensed/assembled-mod.cpp"


def mod_signatures():
    text = open(MOD, encoding="utf-8").read()
    sigs = re.findall(r'LR"\((.*?)\)"', text, re.S)
    out = []
    for s in sigs:
        s = s.strip()
        # keep only things that look like C++ symbol signatures
        if "::" in s or "vftable" in s:
            out.append(s)
    return sorted(set(out))


def load_syms(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return [l.rstrip("\n") for l in f]


def main():
    sigs = mod_signatures()
    print("mod signatures: %d" % len(sigs))

    pools = {
        "Taskbar": load_syms("symbols/Taskbar_new.txt"),
        "Taskbar.View": load_syms("symbols/TaskbarView_new.txt"),
    }

    # Pre-undecorate the pools (only mangled entries interest us).
    undecoded = {}
    for name, syms in pools.items():
        d = {}
        for s in syms:
            if s.startswith("?"):
                u = undecorate(s)
                if u:
                    d.setdefault(norm(u), s)
        undecoded[name] = d
        print("%-14s %d mangled symbols -> %d distinct undecorated" %
              (name, sum(1 for s in syms if s.startswith("?")), len(d)))

    misses = []
    for s in sigs:
        n = norm(s)
        hit = None
        for name, d in undecoded.items():
            if n in d:
                hit = (name, d[n])
                break
        if hit:
            print("OK      %-22s %s" % (hit[0], n[:110]))
        else:
            # data symbols (vftable) are not functions; report separately
            print("MISS    %-22s %s" % ("?", n[:110]))
            misses.append(s)

    print("\n=== %d/%d unresolved ===" % (len(misses), len(sigs)))
    for s in misses:
        print("  *", s)


if __name__ == "__main__":
    main()
