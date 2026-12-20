#!/usr/bin/env python3
"""XDXF (el de build_xdxf.py) → StarDict con definiciones HTML, para CrossPoint.
Uso: python3 tools/xdxf_a_stardict.py build/es.xdxf salida/Diccionario-espanol
CrossPoint busca en el .idx con asciiCaseCmp (mayúsculas ASCII = minúsculas; el resto, byte a byte)."""
import re, sys, struct, html
src, stem = sys.argv[1], sys.argv[2]
data = open(src, encoding="utf-8").read()
name = html.unescape(re.search(r"<full_name>(.*?)</full_name>", data).group(1))
desc = html.unescape(re.search(r"<description>(.*?)</description>", data, re.S).group(1))
arts = {}
for m in re.finditer(r"<ar><k>(.*?)</k><def>(.*?)</def></ar>", data, re.S):
    k = html.unescape(m.group(1)).strip()
    if not k: continue
    d = m.group(2)
    arts[k] = arts[k] + "<hr/>" + d if k in arts else d   # misma palabra dos veces: una entrada
del data
def key(w):
    b = w.encode("utf-8")
    return (bytes(c + 32 if 65 <= c <= 90 else c for c in b), b)
words = sorted(arts, key=key)
idx = bytearray(); off = 0
with open(stem + ".dict", "wb") as dic:
    for w in words:
        d = arts[w].encode("utf-8")
        dic.write(d)
        idx += w.encode("utf-8") + b"\0" + struct.pack(">II", off, len(d))
        off += len(d)
open(stem + ".idx", "wb").write(idx)
with open(stem + ".ifo", "w", encoding="utf-8") as f:
    f.write("StarDict's dict ifo file\nversion=3.0.0\n")
    f.write(f"wordcount={len(words)}\nidxfilesize={len(idx)}\nbookname={name}\n")
    f.write(f"description={desc}\nsametypesequence=h\n")
print(len(words), "entradas ·", off // 1048576, "MB de definiciones")
