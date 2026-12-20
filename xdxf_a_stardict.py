#!/usr/bin/env python3
"""XDXF (el de build_xdxf.py) → StarDict con definiciones HTML, para CrossPoint.
Uso: python3 tools/xdxf_a_stardict.py build/es.xdxf salida/Diccionario-espanol [salida/web]
Con el tercer argumento, además, el diccionario en trozos JSON para la web de Pockit: <3 letras>.json con
{palabra: definición HTML}, las 3 primeras letras sin tildes ni mayúsculas (4 en los trozos de partidos.json); igual que en lectura.js.
CrossPoint busca en el .idx con asciiCaseCmp (mayúsculas ASCII = minúsculas; el resto, byte a byte)."""
import re, sys, struct, html, os, json, unicodedata, collections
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

def web_clave(w, n=3):
    f = unicodedata.normalize("NFD", w.lower())
    f = "".join(c for c in f if not unicodedata.combining(c) and c.isalnum())[:n]
    return "".join(c if c in "abcdefghijklmnopqrstuvwxyz0123456789" else "_" for c in f).ljust(n, "_")

if len(sys.argv) > 3:
    out = sys.argv[3]
    os.makedirs(out, exist_ok=True)
    trozos = collections.defaultdict(dict)
    for w in words: trozos[web_clave(w)][w] = arts[w]
    # Los trozos grandes (más de 2 MB), por 4 letras; partidos.json dice cuáles
    partidos = [k for k, v in trozos.items() if sum(len(x) + len(y) for x, y in v.items()) > 2_000_000]
    for k in partidos:
        for w, d in trozos.pop(k).items(): trozos[web_clave(w, 4)][w] = d
    for k, v in trozos.items():
        with open(os.path.join(out, k + ".json"), "w", encoding="utf-8") as f: json.dump(v, f, ensure_ascii=False, separators=(",", ":"))
    json.dump(sorted(partidos), open(os.path.join(out, "partidos.json"), "w"))
    print(len(trozos), "trozos para la web,", len(partidos), "partidos")
