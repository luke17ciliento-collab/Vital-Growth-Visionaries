"""Minimal MEGA public-folder downloader.
usage: mega_folder.py <folder_id> <folder_key_b64url> <out_dir> [--list] [--only <substring>]"""
import sys, os, json, base64, struct, urllib.request
from Crypto.Cipher import AES
from Crypto.Util import Counter

fid, fkey, out = sys.argv[1], sys.argv[2], sys.argv[3]
ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None

def b64d(s): s = s.replace("-", "+").replace("_", "/").replace(",", ""); return base64.b64decode(s + "=" * (-len(s) % 4))
def a32(b): return list(struct.unpack(">%dI" % (len(b) // 4), b))
def tob(a): return struct.pack(">%dI" % len(a), *a)
def api(req, n=fid):
    r = urllib.request.Request(f"https://g.api.mega.co.nz/cs?id=0&n={n}", data=json.dumps([req]).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=60) as f: return json.loads(f.read())[0]

master = b64d(fkey)
def dec_key(k):
    for part in k.split("/"):                      # a node can carry several "owner:key" pairs
        raw = b64d(part.split(":")[1])
        if raw and len(raw) % 16 == 0: return a32(AES.new(master, AES.MODE_ECB).decrypt(raw))
    return None
def dec_attr(a, key):
    s = AES.new(tob(key), AES.MODE_CBC, b"\0" * 16).decrypt(b64d(a)).rstrip(b"\0").decode("utf-8", "ignore")
    return json.loads(s[4:]) if s.startswith("MEGA") else {}

nodes = api({"a": "f", "c": 1, "ca": 1, "r": 1})["f"]
names, files = {}, []
for nd in nodes:
    if "k" not in nd or ":" not in nd["k"]: continue
    k = dec_key(nd["k"])
    if not k: continue
    if nd["t"] == 0:      # file: 8-word key -> AES key + IV
        key = [k[0] ^ k[4], k[1] ^ k[5], k[2] ^ k[6], k[3] ^ k[7]]; iv = k[4:6]
        names[nd["h"]] = (dec_attr(nd["a"], key).get("n", nd["h"]), nd["p"]); files.append((nd["h"], nd["s"], key, iv))
    else:
        names[nd["h"]] = (dec_attr(nd["a"], k).get("n", nd["h"]), nd["p"])
def path(h):
    parts = []
    while h in names: nm, p = names[h]; parts.append(nm); h = p
    return "/".join(reversed(parts))
for h, size, key, iv in files:
    rel = path(h)
    if rel.lower().rsplit(".", 1)[-1] not in ("mov", "mp4", "png", "jpg", "jpeg", "heic", "webp", "zip"): continue
    if ONLY and ONLY not in rel: continue
    print(f"{size:>12}  {rel}", flush=True)
    if "--list" in sys.argv: continue
    dst = os.path.join(out, rel)
    if os.path.exists(dst) and os.path.getsize(dst) == size: continue
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    url = api({"a": "g", "g": 1, "n": h, "ssl": 2})["g"].replace("http://", "https://")
    dec = AES.new(tob(key), AES.MODE_CTR, counter=Counter.new(128, initial_value=((iv[0] << 32) + iv[1]) << 64))
    with urllib.request.urlopen(url, timeout=600) as r, open(dst, "wb") as f:
        while True:
            c = r.read(1 << 20)
            if not c: break
            f.write(dec.decrypt(c))
    assert os.path.getsize(dst) == size, rel
