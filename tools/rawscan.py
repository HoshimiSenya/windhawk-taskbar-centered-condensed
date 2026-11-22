"""Extract MSVC-mangled symbol names by scanning raw PDB bytes.

Robust against MSF directory quirks: PDB symbol records store mangled names as
plain NUL-terminated ASCII, so a byte-level scan recovers them reliably.
"""
import re
import sys

NAME_START = re.compile(rb"\?(?:\?|_|[A-Za-z])[A-Za-z0-9_@$?<>:.\-]{2,300}")


def scan(path):
    data = open(path, "rb").read()
    names = set()
    for m in NAME_START.finditer(data):
        # names are NUL-terminated; take up to the first NUL or non-name byte
        start = m.start()
        end = data.find(b"\x00", start, start + 400)
        if end < 0:
            continue
        raw = data[start:end]
        try:
            s = raw.decode("ascii")
        except UnicodeDecodeError:
            continue
        if len(s) < 6:
            continue
        names.add(s)
    return names


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    names = scan(src)
    with open(dst, "w", encoding="utf-8") as f:
        for n in sorted(names):
            f.write(n + "\n")
    print("%s: %d names -> %s" % (src, len(names), dst))
