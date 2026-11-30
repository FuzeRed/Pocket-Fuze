#!/usr/bin/env python3
"""Replace Pocket Mortys' game server URL in global-metadata.dat.
usage: python patch_metadata.py <global-metadata.dat> [new_url]
Writes <file>.orig as a backup, then patches in place."""
import struct, sys, shutil, os
path = sys.argv[1]
new = (sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:8080").encode()
old = b"https://{0}.game.bps-pmnet.com"
assert len(new) <= len(old), "new URL must be <= 30 bytes"
if not os.path.exists(path + ".orig"):
    shutil.copyfile(path, path + ".orig")
d = bytearray(open(path, "rb").read())
assert struct.unpack_from("<I", d, 0)[0] == 0xFAB11BAF, "not a metadata file"
slo, sls, sldo, _ = struct.unpack_from("<iiii", d, 8)

# 1) string-literal table entry (length, dataIndex) + its data
done = 0
for i in range(sls // 8):
    ln, idx = struct.unpack_from("<II", d, slo + i * 8)
    if ln == len(old) and d[sldo + idx: sldo + idx + ln] == old:
        d[sldo + idx: sldo + idx + len(old)] = new.ljust(len(old), b"\0")
        struct.pack_into("<I", d, slo + i * 8, len(new))
        done += 1

# 2) const default-value blob (length byte = len*2, then bytes)
pat = bytes([len(old) * 2]) + old
pos = d.find(pat)
while pos >= 0:
    d[pos] = len(new) * 2
    d[pos + 1: pos + 1 + len(old)] = new.ljust(len(old), b"\0")
    done += 1
    pos = d.find(pat, pos + 1)

open(path, "wb").write(d)
print(f"patched {done} location(s) -> {new.decode()}")
