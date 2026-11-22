"""Minimal MSF/PDB reader: dump public symbol names + CodeView RSDS info from a PE."""
import struct
import sys
import os

MSF_MAGIC = b"Microsoft C/C++ MSF 7.00\r\n\x1aDS\x00\x00\x00"


def read_pe_pdb_info(pe_path):
    data = open(pe_path, "rb").read()
    results = []
    idx = 0
    while True:
        idx = data.find(b"RSDS", idx)
        if idx < 0:
            break
        if idx + 24 <= len(data):
            guid = data[idx + 4:idx + 20]
            age = struct.unpack_from("<I", data, idx + 20)[0]
            end = data.find(b"\x00", idx + 24, idx + 24 + 520)
            path = data[idx + 24:end if end > 0 else idx + 24]
            results.append((guid, age, path.decode("utf-8", "replace")))
        idx += 4
    return results


def fmt_guid(g):
    d1, d2, d3 = struct.unpack_from("<IHH", g, 0)
    rest = g[8:]
    return "%08X%04X%04X%s" % (d1, d2, d3, rest.hex().upper())


class Msf:
    def __init__(self, path):
        self.data = open(path, "rb").read()
        assert self.data[:32] == MSF_MAGIC, "not an MSF file"
        (self.block_size, self.free_block_map, self.num_blocks,
         self.dir_bytes, self.unknown, self.block_map_addr) = struct.unpack_from("<6I", self.data, 32)
        dir_block_count = (self.dir_bytes + self.block_size - 1) // self.block_size
        # the block map is a contiguous run of blocks starting at block_map_addr
        bm_start = self.block_map_addr * self.block_size
        bm_raw = self.data[bm_start:bm_start + 4 * dir_block_count]
        bm = struct.unpack_from("<%dI" % (len(bm_raw) // 4), bm_raw, 0)
        self.dir_data = b"".join(
            self.data[b * self.block_size:(b + 1) * self.block_size] for b in bm)[:self.dir_bytes]
        self.num_streams = struct.unpack_from("<I", self.dir_data, 0)[0]
        self.stream_sizes = struct.unpack_from("<%dI" % self.num_streams, self.dir_data, 4)
        off = 4 + 4 * self.num_streams
        self.stream_blocks = []
        for size in self.stream_sizes:
            n = (size + self.block_size - 1) // self.block_size
            blocks = struct.unpack_from("<%dI" % n, self.dir_data, off) if n else ()
            off += 4 * n
            self.stream_blocks.append(blocks)

    def read_stream(self, i):
        if i >= self.num_streams:
            return b""
        size = self.stream_sizes[i]
        chunks = [self.data[b * self.block_size:(b + 1) * self.block_size]
                  for b in self.stream_blocks[i]]
        return b"".join(chunks)[:size]

    def pdb_info(self):
        s = self.read_stream(1)
        version, signature, age = struct.unpack_from("<3I", s, 0)
        guid = s[12:28]
        return {"version": version, "signature": signature, "age": age,
                "guid": fmt_guid(guid)}


def find_dbi(msf):
    for i in range(msf.num_streams):
        s = msf.read_stream(i)
        if len(s) > 8 and struct.unpack_from("<I", s, 4)[0] == 19990903:
            return i, s
    return None, None


PUB_KINDS = {0x110E: "S_PUB32", 0x110C: "S_LDATA32", 0x110D: "S_GDATA32"}


def dump_symbols(pdb_path):
    msf = Msf(pdb_path)
    info = msf.pdb_info()
    dbi_idx, dbi = find_dbi(msf)
    if dbi is None:
        raise SystemExit("no DBI stream")
    sym_stream = struct.unpack_from("<H", dbi, 20)[0]
    sym = msf.read_stream(sym_stream)
    names = []
    off = 0
    n = len(sym)
    while off + 4 <= n:
        rec_len, kind = struct.unpack_from("<HH", sym, off)
        if rec_len < 2 or off + 4 + rec_len - 2 > n:
            break
        payload = sym[off + 4: off + 4 + rec_len - 2]
        if kind in PUB_KINDS and len(payload) > 10:
            # S_PUB32: uint32 flags, uint32 offset, uint16 segment, char name[]
            name = payload[10:].split(b"\x00")[0]
            names.append((kind, name.decode("utf-8", "replace")))
        off += 4 + rec_len - 2
    return info, names


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "pe":
        for guid, age, path in read_pe_pdb_info(sys.argv[2]):
            print("%s  age=%d  %s" % (fmt_guid(guid), age, path))
    elif cmd == "pdb":
        info, names = dump_symbols(sys.argv[2])
        print("GUID=%s age=%d version=%d n_symbols=%d" %
              (info["guid"], info["age"], info["version"], len(names)))
        out = sys.argv[3] if len(sys.argv) > 3 else None
        if out:
            with open(out, "w", encoding="utf-8") as f:
                for kind, name in names:
                    f.write(name + "\n")
            print("wrote", out)
