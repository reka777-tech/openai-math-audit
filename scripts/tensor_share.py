import os
import pickle, json, collections, re

BASE = os.environ.get("MATH_RESEARCH", ".")
R = pickle.load(open(BASE + "/graph4_reach.pkl", "rb"))
reach = R["reach"]; roots = R["roots"]; bit_of = R["bit_of"]
txt = open(BASE + "/data/formalization.yaml", encoding="utf-8").read()
st = txt.split("status:")[1].split("automation:")[0]
ent = re.findall(r"comparator_config: (\S+)\s+declaration: (\S+)\s+file: (\S+)", st)
cfg = collections.defaultdict(list)
for c, d, f in ent:
    cfg[f[:-5].replace("/", ".")].append(c.split("/")[-1])

TF = "OAI.NumberTheory.Transcendence.Tensor"
tmask = 0
for n, b in reach.items():
    if n == TF or n.startswith(TF + "."):
        tmask |= b
tr = [r for r in roots if bit_of[r] & tmask]

print("Tensor-dependent roots:", len(tr))
rows = []
for r in tr:
    br = bit_of[r]
    tot = sum(1 for b in reach.values() if b & br)
    tin = sum(1 for n, b in reach.items() if (n == TF or n.startswith(TF + ".")) and (b & br))
    rows.append((tin / tot if tot else 0, tin, tot, r, sorted(set(cfg[r]))[:1]))
rows.sort(reverse=True)
for frac, tin, tot, r, c in rows:
    print(f"  {frac*100:5.1f}%  tensor={tin:4d}  total={tot:5d}  {r.split('.')[-1]:28s} {c}")
