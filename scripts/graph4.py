import os
import re, json, collections, pickle

BASE = os.environ.get("MATH_RESEARCH", ".")

deps = collections.defaultdict(set)
modules = set()
external = collections.Counter()
with open(BASE + "/data/imports3.txt", encoding="utf-8", errors="replace") as f:
    for line in f:
        if ":" not in line:
            continue
        p, rhs = line.rstrip("\n").rsplit(":", 1)
        p = p.replace("\\", "/")
        if p.startswith("./"):
            p = p[2:]
        if not p.endswith(".lean"):
            continue
        mod = p[:-5].replace("/", ".")
        m = re.search(r"import\s+(\S+)", rhs)
        if not m:
            continue
        tgt = m.group(1).strip()
        modules.add(mod)
        if tgt.startswith("OAI") or tgt.startswith("ComparatorChallenges"):
            deps[mod].add(tgt)
            modules.add(tgt)
        else:
            external[tgt.split(".")[0]] += 1
print("modules", len(modules), "edges", sum(len(v) for v in deps.values()), flush=True)

txt = open(BASE + "/data/formalization.yaml", encoding="utf-8").read()
st = txt.split("status:")[1].split("automation:")[0]
ent = re.findall(r"comparator_config: (\S+)\s+declaration: (\S+)\s+file: (\S+)", st)
roots = sorted(set(e[2][:-5].replace("/", ".") for e in ent))
bit_of = {r: (1 << i) for i, r in enumerate(roots)}

parents_of = collections.defaultdict(list)
for m in modules:
    for d in deps.get(m, ()):
        if d in modules:
            parents_of[d].append(m)

indeg = {m: sum(1 for d in deps.get(m, ()) if d in modules) for m in modules}
q = collections.deque(m for m in modules if indeg[m] == 0)
order = []
while q:
    m = q.popleft()
    order.append(m)
    for p in parents_of.get(m, ()):
        indeg[p] -= 1
        if indeg[p] == 0:
            q.append(p)
print("order", len(order), "of", len(modules), flush=True)

reach = {}
for m in reversed(order):
    b = bit_of.get(m, 0)
    for p in parents_of.get(m, ()):
        rp = reach.get(p)
        if rp:
            b |= rp
    reach[m] = b

fan = {n: b.bit_count() for n, b in reach.items()}
top = sorted(((c, n) for n, c in fan.items() if c > 0), reverse=True)[:100]
cs = {r: sum(1 for b in reach.values() if b & bit_of[r]) for r in roots}

res = {"modules": len(modules), "edges": sum(len(v) for v in deps.values()), "roots": len(roots),
       "external_top": external.most_common(10), "fanin_top": top, "closure_sizes": cs}
json.dump(res, open(BASE + "/graph4_res.json", "w"), ensure_ascii=False, indent=1)
pickle.dump({"reach": reach, "roots": roots, "bit_of": bit_of}, open(BASE + "/graph4_reach.pkl", "wb"))
pickle.dump({"deps": {k: list(v) for k, v in deps.items()}, "parents": {k: v for k, v in parents_of.items()}},
            open(BASE + "/graph4_graph.pkl", "wb"))

print("Main closure check:", cs.get("OAI.InformationTheory.AmplitudeDamping.Main"))
vals = sorted(cs.values())
print("closure min", vals[0], "median", vals[len(vals)//2], "max", vals[-1], "sum", sum(vals))
print("top fanin:")
for c, n in top[:15]:
    print(f"  {c:4d}  {n}")
