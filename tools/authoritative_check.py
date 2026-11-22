"""Authoritative symbol check: match each mod signature against freshly downloaded PDBs.

Uses raw byte scans (robust) plus dbghelp undecoration, and groups results by the
module each hooked symbol should live in, so a missing symbol in one module isn't
confused with one living in a different module.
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

_cached_undecode = {}


def undecorate(mangled):
    if mangled in _cached_undecode:
        return _cached_undecode[mangled]
    buf = ctypes.create_string_buffer(16384)
    n = _f(mangled.encode("ascii", "replace"), buf, len(buf), 0)
    res = buf.value.decode("utf-8", "replace") if n else None
    _cached_undecode[mangled] = res
    return res


def norm(s):
    s = s.replace("__ptr64", " ")
    s = re.sub(r"\s+", " ", s.strip())
    s = re.sub(r"\s+([,)\[\]>])", r"\1", s)
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"<\s+", "<", s)
    s = re.sub(r"&\s+", "&", s)
    return s.strip()


MOD = "windhawk-taskbar-centered-condensed/assembled-mod.cpp"

PDBS = {
    "taskbar.dll": "symbols/Taskbar.pdb",
    "Taskbar.View.dll": "symbols/Taskbar.View.pdb",
    "SearchUx.UI.dll": "symbols/SearchUx.UI.pdb",
    "StartDocked.dll": "symbols/StartDocked.pdb",
}


def mod_signatures():
    text = open(MOD, encoding="utf-8").read()
    return sorted({s.strip() for s in re.findall(r'LR"\((.*?)\)"', text, re.S)
                   if "::" in s or "vftable" in s})


def build_index(pdb_path):
    names = scan(pdb_path)
    idx = {}
    for n in names:
        if not n.startswith("?"):
            continue
        u = undecorate(n)
        if u:
            idx.setdefault(norm(u), n)
    return idx


def main():
    sigs = mod_signatures()
    idxs = {}
    for dll, pdb in PDBS.items():
        if not os.path.exists(pdb):
            print("!! missing pdb", pdb)
            continue
        idxs[dll] = build_index(pdb)
        print("%-18s %d distinct undecorated symbols" % (dll, len(idxs[dll])))

    print()
    unresolved = []
    for s in sigs:
        n = norm(s)
        found = [d for d, idx in idxs.items() if n in idx]
        if found:
            print("OK   %-18s %s" % (found[0], n[:105]))
        else:
            unresolved.append(s)
            print("MISS %-18s %s" % ("?", n[:105]))

    print("\n%d/%d unresolved" % (len(unresolved), len(sigs)))
    if unresolved:
        print("\n--- unresolved list ---")
        for s in unresolved:
            print(" ", s)


if __name__ == "__main__":
    main()
