import os
import pickle, collections, re, os, json

BASE = os.environ.get("MATH_RESEARCH", ".")
R = pickle.load(open(BASE + "/graph3_reach.pkl", "rb"))
reach = R["reach"]; roots = R["roots"]; bit_of = R["bit_of"]
cs = json.load(open(BASE + "/graph3_res.json"))["closure_sizes"]

txt = open(BASE + "/data/formalization.yaml", encoding="utf-8").read()
st = txt.split("status:")[1].split("automation:")[0]
ent = re.findall(r"comparator_config: (\S+)\s+declaration: (\S+)\s+file: (\S+)", st)
cfg_of = collections.defaultdict(list)
for cfg, decl, file in ent:
    cfg_of[file[:-5].replace("/", ".")].append(cfg)

# modules with fan-in exactly 25 (max)
mx = max(b.bit_count() for b in reach.values())
print("max fanin:", mx)
top_mods = [n for n, b in reach.items() if b.bit_count() == mx]
print("modules at max fanin:", len(top_mods))
c = collections.Counter(".".join(n.split(".")[:6]) for n in top_mods)
for k, v in c.most_common(15):
    print(f"  {v:4d}  {k}")

# union size of the 25
mask = 0
for n in top_mods:
    mask |= reach[n]
union_nodes = sum(1 for b in reach.values() if b & mask)
print("union of these roots' closures:", union_nodes, "modules")
rs = [r for r in roots if bit_of[r] & mask]
print("roots count:", len(rs))
for r in sorted(rs):
    print(f"  closure={cs.get(r,0):6d}  {r}  {cfg_of.get(r)}")

# lines in Tensor subtree
root = BASE + "/data/oai-math/lean/OAI/NumberTheory/Transcendence/Tensor"
lines = 0
files = 0
for dp, dn, fn in os.walk(root):
    for f in fn:
        if f.endswith(".lean"):
            p = os.path.join(dp, f)
            lines += sum(1 for _ in open(p, encoding="utf-8", errors="replace"))
            files += 1
print("Tensor subtree:", files, "files,", lines, "lines")

# biggest closures with configs
print("\nTop closures:")
for r, v in sorted(cs.items(), key=lambda x: -x[1])[:15]:
    print(f"  {v:6d}  {r}  {cfg_of.get(r)}")
