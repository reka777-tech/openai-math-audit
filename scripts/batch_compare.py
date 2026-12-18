import os, re, sys, json, shutil, subprocess, time

BASE = os.environ.get("MATH_RESEARCH", ".")
CORPUS = BASE + "/data/oai-math/lean"
PROJ = os.environ.get("LEAN_PROJECT", "../lean-proof-check")
COMPARATOR = os.environ.get("COMPARATOR_EXE", "comparator")
LEAN4EXPORT = os.environ.get("LEAN4EXPORT", "lean4export")
IMP = re.compile(r"^[ \t]*(?:(?:public|private)[ \t]+)?(?:meta[ \t]+)?import[ \t]+(?:all[ \t]+)?([^\s]+)", re.M)

ENV = dict(os.environ)
ENV["PATH"] = ENV.get("PATH", "")
LAKE = os.environ.get("LAKE", "lake")
ENV["COMPARATOR_LEAN4EXPORT"] = LEAN4EXPORT

def norm(txt):
    return txt.replace("\\", "/")

def mod_file(root, mod):
    return os.path.join(root, *mod.split(".")) + ".lean"

def preflight_copy(starts):
    seen, stack, copied = set(), list(starts), 0
    while stack:
        m = stack.pop()
        if m in seen:
            continue
        seen.add(m)
        d = mod_file(PROJ, m)
        if not os.path.exists(d):
            s = mod_file(CORPUS, m)
            if os.path.exists(s):
                os.makedirs(os.path.dirname(d), exist_ok=True)
                shutil.copyfile(s, d)
                copied += 1
            else:
                print("MISSING in corpus:", m, flush=True)
                continue
        for tgt in IMP.findall(open(d, encoding="utf-8", errors="replace").read()):
            if (tgt.startswith("OAI") or tgt.startswith("ComparatorChallenges")) and tgt not in seen:
                stack.append(tgt)
    return len(seen), copied

def main(roots_list_file):
    roots = [l.strip() for l in open(roots_list_file) if l.strip() and not l.startswith("#")]
    txt = open(BASE + "/data/formalization.yaml", encoding="utf-8").read()
    st = txt.split("status:")[1].split("automation:")[0]
    ent = re.findall(r"comparator_config: (\S+)\s+declaration: (\S+)\s+file: (\S+)", st)
    cfg_of = {}
    for c, d, f in ent:
        cfg_of.setdefault(f[:-5].replace("/", "."), []).append(c)

    jobs = []
    for r in roots:
        cfgs = sorted(set(cfg_of.get(r, [])))
        for c in cfgs:
            name = c.split("/")[-1]
            j = json.load(open(os.path.join(CORPUS, c), encoding="utf-8"))
            ch_mod = j["challenge_module"]; sol_mod = j["solution_module"]
            # copy challenge files
            ch_src = mod_file(CORPUS, ch_mod); ch_dst = mod_file(PROJ, ch_mod)
            os.makedirs(os.path.dirname(ch_dst), exist_ok=True)
            shutil.copyfile(ch_src, ch_dst)
            dst_json = os.path.join(PROJ, c)
            os.makedirs(os.path.dirname(dst_json), exist_ok=True)
            shutil.copyfile(os.path.join(CORPUS, c), dst_json)
            n1, c1 = preflight_copy([sol_mod, ch_mod])
            jobs.append({"root": r, "cfg": c, "challenge": ch_mod, "solution": sol_mod,
                         "theorems": j["theorem_names"], "closure": n1, "copied": c1})
    json.dump(jobs, open(BASE + "/batch_jobs.json", "w"), indent=1)
    print(f"jobs={len(jobs)}", flush=True)
    for j in jobs:
        print(f"  {j['cfg']} closure={j['closure']} copied={j['copied']}", flush=True)

    # build all targets in one lake call
    targets = sorted(set([j["solution"] for j in jobs] + [j["challenge"] for j in jobs]))
    print("building", len(targets), "targets...", flush=True)
    t0 = time.time()
    with open(BASE + "/batch_build.log", "w") as lf:
        rc = subprocess.run([LAKE, "build"] + targets, cwd=PROJ, env=ENV, stdout=lf, stderr=subprocess.STDOUT, timeout=7200).returncode
    print(f"build rc={rc} t={time.time()-t0:.0f}s", flush=True)

    # run comparator per job
    for j in jobs:
        t0 = time.time()
        out = ""
        try:
            p = subprocess.run([LAKE, "env", COMPARATOR, j["cfg"]], cwd=PROJ, env=ENV,
                               capture_output=True, text=True, timeout=1800)
            out = (p.stdout or "") + (p.stderr or "")
        except subprocess.TimeoutExpired as e:
            out = "TIMEOUT"
        ok = "Your solution is okay!" in out
        j["ok"] = ok
        j["t"] = round(time.time() - t0)
        j["out_tail"] = out.strip().splitlines()[-8:]
        with open(BASE + "/batch_results.jsonl", "a", encoding="utf-8") as rf:
            rf.write(json.dumps(j, ensure_ascii=False) + "\n")
        print(f"{'OK ' if ok else 'FAIL'} {j['cfg']} t={j['t']}s | {out.strip().splitlines()[-1][:120] if out.strip() else ''}", flush=True)
        if not ok:
            print("   tail:", j["out_tail"], flush=True)

if __name__ == "__main__":
    main(sys.argv[1])
