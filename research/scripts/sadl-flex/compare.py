"""Crooked's flex numbers with the old and the new code, on the same real responses and clock: every difference."""
import json, sys
from pathlib import Path
a, b = (Path(p) / "leagues/crooked/2026/week16" for p in sys.argv[1:3])
load = lambda d, f: json.loads((d / f).read_text())
fa, fb = (load(d, "flex/frozen.json")["players"] for d in (a, b))
num = ("mu", "sigma", "min", "max", "swing", "floor", "ceiling", "parts", "ranks", "eff")
print("players", len(fa), len(fb), "| same ids:", fa.keys() == fb.keys(), "| players with any different number:", sum(any(fa[p].get(k) != fb[p].get(k) for k in num) for p in fa))
print("different tags:", [(p, fa[p].get("reasons"), fa[p].get("flags"), "->", fb[p].get("reasons"), fb[p].get("flags")) for p in fa if (fa[p].get("reasons"), fa[p].get("flags")) != (fb[p].get("reasons"), fb[p].get("flags"))])
pa, pb = load(a, "consensus.json"), load(b, "consensus.json")
def walk(x, y, path=""):
    if isinstance(x, dict) and isinstance(y, dict):
        for k in sorted(set(x) | set(y)): yield from walk(x.get(k, "<none>"), y.get(k, "<none>"), f"{path}/{k}")
    elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
        for i, (u, v) in enumerate(zip(x, y)): yield from walk(u, v, f"{path}[{i}]")
    elif x != y: yield path, str(x)[:80], str(y)[:80]
d = list(walk(pa, pb)); print("page differences:", len(d)); [print("  ", *x) for x in d[:12]]
