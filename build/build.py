#!/usr/bin/env python3
"""Build site/index.html from the data modules and template.html."""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import data_common as DC, data_lnd, data_cln

def key(v):
    p = [int(x) for x in v.split(".")]
    if p[0] == 0: p = p[1:]
    return p + [0] * (4 - len(p))

def ser(v):
    p = v.split(".")
    return "0." + p[1] if p[0] == "0" else p[0] + "." + p[1]

# ---------- geometry (shared by both implementations) ----------
mods = [data_lnd, data_cln]
count = {g[0]: max(sum(1 for c in m.COMPS if c["g"] == g[0]) for m in mods) for g in DC.GROUPS}
names = {g[0]: (g[1], g[2]) for g in DC.GROUPS}
def gh(n, cols): return 34 + math.ceil(n / cols) * 30 + 4
G = {}
def grp(k, x, y, w, cols=1, **kw):
    G[k] = dict(n=names[k][0], ne=names[k][1], x=x, y=y, w=w, cols=cols, h=gh(count[k], cols), **kw)
G["if"] = dict(n=names["if"][0], ne=names["if"][1], x=40, y=24, w=1050, h=56, row=1, cx=160, cw=104)
assert 160 + count["if"] * 114 <= 1090, "too many interface chips"
grp("p2p", 40, 130, 220)
grp("ch", 300, 130, 360, 2)
grp("pay", 300, G["ch"]["y"] + G["ch"]["h"] + 30, 360, 2)
grp("oc", 300, G["pay"]["y"] + G["pay"]["h"] + 30, 360, 2)
grp("bk", 40, G["oc"]["y"], 220)
grp("wal", 700, 130, 210)
grp("tool", 940, 130, 150, ext=1)
assert G["p2p"]["y"] + G["p2p"]["h"] < G["bk"]["y"] - 40
VBW, VBH = 1120, max(g["y"] + g["h"] for g in G.values()) + 26

ch, pay, oc, p2p, bk, wal, tool = (G[k] for k in ("ch", "pay", "oc", "p2p", "bk", "wal", "tool"))
pb = p2p["y"] + p2p["h"]
paths = {
 ("if", "ch"): f"M480 80 L480 {ch['y']-2}",
 ("p2p", "ch"): f"M260 {ch['y']+70} L298 {ch['y']+70}",
 ("p2p", "pay"): f"M150 {pb} L150 {pay['y']+80} L298 {pay['y']+80}",
 ("pay", "ch"): f"M480 {pay['y']} L480 {ch['y']+ch['h']+2}",
 ("wal", "ch"): f"M700 {ch['y']+70} L662 {ch['y']+70}",
 ("ch", "oc"): f"M300 {ch['y']+ch['h']-40} L284 {ch['y']+ch['h']-40} L284 {oc['y']+40} L298 {oc['y']+40}",
 ("bk", "oc"): f"M260 {oc['y']+70} L298 {oc['y']+70}",
 ("oc", "wal"): f"M660 {oc['y']+90} L680 {oc['y']+90} L680 {wal['y']+wal['h']-28} L698 {wal['y']+wal['h']-28}",
 ("tool", "if"): f"M1015 {tool['y']} L1015 82",
}
E = [[nj, ne, f, to, paths[(f, to)], mj, me, dash] for (f, to, nj, ne, mj, me, dash) in DC.EDGES]

# ---------- per-implementation data ----------
def build_impl(m):
    I = m.IMPL
    V = []
    for v, tag, d in I["V"]:
        lab = tag if I["key"] == "lnd" else "v" + v
        V.append(dict(v=v, s=ser(v), d=d, lab=lab, tag=tag))
    V.sort(key=lambda o: key(o["v"]))
    pl = I["plan"]
    plan = dict(v=pl["v"], s=ser(pl["v"]), d="", lab=pl["lab"], sched=pl["sched"], src=pl["src"])
    def by_date(ad):
        cands = [o for o in V if o["d"] >= ad]
        return min(cands, key=lambda o: o["d"])["v"] if cands else pl["v"]
    C = []
    for c in m.COMPS:
        a = c["a"]
        if c["ad"]: a = by_date(c["ad"])
        if a == "9999": a = None
        C.append([c["id"], c["g"], c["ja"], c["en"], a, c["r"], c["cf"], c["nj"], c["ne"], c["src"], c["st"], c["bolt"], c["dj"], c["de"], c["ad"]])
    ids = {c[0] for c in C}
    for e in m.EV: assert e[1] in ids, ("EV", e)
    for p in m.PCH: assert p[0] in ids, ("PCH", p)
    return dict(key=I["key"], name=I["name"], repo=I["repo"], V=V, plan=plan, C=C,
                EV=[list(e) for e in m.EV], PCH=[list(p) for p in m.PCH], EVD=m.EVD), V, ids

impl = {}
listed = {}
for m in mods:
    d, V, ids = build_impl(m)
    impl[d["key"]] = d
    listed[d["key"]] = (V, ids, d["plan"]["v"])

def snap(k, v):
    V, _, pv = listed[k]
    if v == pv: return v
    for o in V:
        if key(o["v"]) >= key(v): return o["v"]
    raise ValueError((k, v))

DISC = []
for d in DC.DISC:
    d = json.loads(json.dumps(d))
    for k, (cs, v) in d["impl"].items():
        for c in cs: assert c in listed[k][1], (d["id"], k, c)
        d["impl"][k] = [cs, snap(k, v)]
    DISC.append(d)

DATA = dict(G=G, E=E, impl=impl, DISC=DISC)

tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
css = open(os.path.join(HERE, "base.css"), encoding="utf-8").read()
out = (tpl.replace("/*__CSS__*/", css)
          .replace("/*__DATA__*/", json.dumps(DATA, ensure_ascii=False, separators=(",", ":")))
          .replace("/*__VBW__*/", str(VBW)).replace("/*__VBH__*/", str(VBH)))
site = os.path.join(HERE, "..", "site")
os.makedirs(site, exist_ok=True)
open(os.path.join(site, "index.html"), "w", encoding="utf-8").write(out)
print("wrote site/index.html", len(out), "bytes; viewBox", VBW, VBH)
print({k: (g["y"], g["h"]) for k, g in G.items()})
