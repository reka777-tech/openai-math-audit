import os
import pickle, os, collections, re

BASE = os.environ.get("MATH_RESEARCH", ".")
PROJ = os.environ.get("LEAN_PROJECT", "../lean-proof-check")
R = pickle.load(open(BASE + "/graph4_reach.pkl", "rb"))
reach = R["reach"]; roots = R["roots"]; bit_of = R["bit_of"]

# built oleans in project
built = set()
lib = os.path.join(PROJ, ".lake", "build", "lib", "lean")
for dp, dn, fn in os.walk(lib):
    for f in fn:
        if f.endswith(".olean"):
            rel = os.path.relpath(os.path.join(dp, f), lib).replace("\\", "/")
            built.add(rel[:-6].replace("/", "."))
print("built oleans:", len(built))

txt = open(BASE + "/data/formalization.yaml", encoding="utf-8").read()
st = txt.split("status:")[1].split("automation:")[0]
ent = re.findall(r"comparator_config: (\S+)\s+declaration: (\S+)\s+file: (\S+)", st)
cfg = collections.defaultdict(list)
for c, d, f in ent:
    cfg[f[:-5].replace("/", ".")].append(c)

rows = []
for r in roots:
    br = bit_of[r]
    closure = [n for n, b in reach.items() if b & br]
    missing = [n for n in closure if n not in built]
    rows.append((len(missing), len(closure), r, sorted(set(cfg[r]))[:2]))
rows.sort()
print("roots with 0 missing (closure fully built):", sum(1 for x in rows if x[0] == 0))
for miss, tot, r, c in rows[:25]:
    print(f"  missing={miss:4d} closure={tot:5d} {r} {c}")
