import os, re, shutil, sys

SRC = os.environ.get("MATH_CORPUS", "./corpus/lean")
DST = os.environ.get("LEAN_PROJECT", "../lean-proof-check")
IMP = re.compile(r"^[ \t]*(?:(?:public|private)[ \t]+)?(?:meta[ \t]+)?import[ \t]+(?:all[ \t]+)?([^\s]+)", re.M)

start = sys.argv[1]
seen = set()
stack = [start]
missing_files = []
while stack:
    m = stack.pop()
    if m in seen:
        continue
    seen.add(m)
    rel = m.replace(".", "/") + ".lean"
    s = os.path.join(SRC, rel)
    if not os.path.exists(s):
        missing_files.append(m)
        continue
    d = os.path.join(DST, rel)
    if not os.path.exists(d):
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(s, d)
    txt = open(s, encoding="utf-8", errors="replace").read()
    for tgt in IMP.findall(txt):
        if tgt.startswith("OAI") or tgt.startswith("ComparatorChallenges"):
            if tgt not in seen:
                stack.append(tgt)
print("closure", len(seen), "missing_in_repo", len(missing_files), missing_files[:5])
