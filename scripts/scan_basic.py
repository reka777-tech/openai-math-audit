import os, re, json, collections

ROOT = os.environ.get("MATH_CORPUS", "./corpus/lean")
out = {}
tot_files = 0
tot_bytes = 0
tot_lines = 0
by_dir = collections.Counter()
markers = {
    "sorry": re.compile(r"\bsorry\b"),
    "admit": re.compile(r"\badmit\b"),
    "native_decide": re.compile(r"\bnative_decide\b"),
    "native_monotonic": re.compile(r"\bnative_monotonic\b"),
    "axiom_kw": re.compile(r"^\s*(?:private\s+|protected\s+)?axiom\b", re.M),
    "implemented_by": re.compile(r"@\[[^\]]*implemented_by"),
    "extern": re.compile(r"@\[[^\]]*\bextern\b"),
    "unsafe": re.compile(r"\bunsafe\s+(?:def|theorem|abbrev|instance)\b"),
    "partial": re.compile(r"\bpartial\s+def\b"),
    "Lean.ofReduceBool": re.compile(r"Lean\.ofReduceBool"),
    "print_axioms": re.compile(r"#print\s+axioms"),
}
mc = {k: 0 for k in markers}
hits = {k: [] for k in markers}

for dp, dn, fn in os.walk(ROOT):
    for f in fn:
        if not f.endswith(".lean"):
            continue
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, ROOT).replace("\\", "/")
        try:
            txt = open(p, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        tot_files += 1
        tot_bytes += len(txt.encode("utf-8"))
        tot_lines += txt.count("\n")
        top = rel.split("/")[0]
        by_dir[top] += 1
        for k, rx in markers.items():
            n = len(rx.findall(txt))
            if n:
                mc[k] += n
                hits[k].append((rel, n))

out["files"] = tot_files
out["lines"] = tot_lines
out["bytes"] = tot_bytes
out["by_top_dir"] = dict(by_dir.most_common(20))
out["markers_total"] = mc
for k in markers:
    hits[k].sort(key=lambda x: -x[1])
    out["hits_" + k] = hits[k][:40]
    out["files_" + k] = len(hits[k])
json.dump(out, open("data/scan_basic.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in out.items() if not k.startswith("hits_")}, ensure_ascii=False, indent=1)[:3000])
print("--- sorry top:")
for h in out["hits_sorry"][:15]:
    print("  ", h)
print("--- native_decide top:")
for h in out["hits_native_decide"][:15]:
    print("  ", h)
print("--- axiom files:", out["files_axiom_kw"])
for h in out["hits_axiom_kw"][:10]:
    print("  ", h)
