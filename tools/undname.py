"""Undecorate MSVC mangled symbols via dbghelp, to mimic Windhawk's signature matching.

Windhawk's SYMBOL_HOOK for C++ takes the *undecorated* signature string, e.g.
    protected: virtual __int64 __cdecl CTaskBand::v_WndProc(struct HWND__ *,unsigned int,...)
and matches it against the PDB public symbols after undecoration. So a signature
still resolves iff some symbol in the PDB undecorates to exactly that string.
"""
import ctypes
import re
import sys
from ctypes import wintypes

dbghelp = ctypes.WinDLL("dbghelp.dll")

UNDNAME_COMPLETE = 0x0000
UNDNAME_NO_LEADING_ACCESS = 0x0002
UNDNAME_NO_MS_KEYWORDS = 0x0004
UNDNAME_NO_FUNCTION_RETURNS = 0x0008
UNDNAME_NO_ALLOCATION_MODEL = 0x0010
UNDNAME_NO_ALLOCATION_LANGUAGE = 0x0020
UNDNAME_NO_MS_THISTYPE = 0x0040
UNDNAME_NO_CV_THISTYPE = 0x0080
UNDNAME_NO_THISTYPE = 0x00C0
UNDNAME_NO_ACCESS_SPECIFIERS = 0x0100
UNDNAME_NO_THROW_SIGNATURES = 0x0200
UNDNAME_NO_MEMBER_TYPE = 0x0400
UNDNAME_NO_RETURN_UDT_MODEL = 0x0800
UNDNAME_32_BIT_DECODE = 0x1000
UNDNAME_NAME_ONLY = 0x2000

UnDecorateSymbolName = dbghelp.UnDecorateSymbolName
UnDecorateSymbolName.argtypes = [ctypes.c_char_p, ctypes.c_char_p, wintypes.DWORD,
                                 wintypes.DWORD]
UnDecorateSymbolName.restype = wintypes.DWORD


def undecorate(mangled, flags=UNDNAME_32_BIT_DECODE):
    buf = ctypes.create_string_buffer(8192)
    n = UnDecorateSymbolName(mangled.encode(), buf, len(buf), flags)
    if not n:
        return None
    return buf.value.decode("utf-8", "replace")


def norm(s):
    return re.sub(r"\s+", " ", s.strip())


def load(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return [l.rstrip("\n") for l in f]


if __name__ == "__main__":
    if sys.argv[1] == "demo":
        for m in sys.argv[2:]:
            print(m)
            for flags, label in [(UNDNAME_32_BIT_DECODE, "plain"),
                                 (UNDNAME_32_BIT_DECODE | UNDNAME_NO_THROW_SIGNATURES,
                                  "nothrow")]:
                print("   %-8s %s" % (label, undecorate(m, flags)))
