"""Preflight перед дорогой сборкой/Comparator: статическая проверка замыкания импортов.

usage: python preflight.py <start_module> [<start_module> ...]
Строит замыкание по ФАКТИЧЕСКИМ импортам файлов проекта (все формы: import/public/private/meta/all),
проверяет, что:
  - каждый импорт корпуса (OAI.* / ComparatorChallenges.*) имеет файл в проекте (или его можно скопировать из корпуса);
  - нет «висячих» импортов;
Возвращает exit 0 если всё ок, 1 — если чего-то не хватает (печатает список).
"""
import os, re, sys, shutil

SRC = os.environ.get("MATH_CORPUS", "./corpus/lean")
DST = os.environ.get("LEAN_PROJECT", "../lean-proof-check")
IMP = re.compile(r"^[ \t]*(?:(?:public|private)[ \t]+)?(?:meta[ \t]+)?import[ \t]+(?:all[ \t]+)?([^\s]+)", re.M)

def solve_mod_file(root, mod):
    rel = mod.replace(".", "/") + ".lean"
    p = os.path.join(root, rel)
    return p if os.path.exists(p) else None

def main(starts):
    seen, stack, missing, copied = set(), list(starts), [], 0
    while stack:
        m = stack.pop()
        if m in seen:
            continue
        seen.add(m)
        d = solve_mod_file(DST, m)
        s = solve_mod_file(SRC, m)
        if not d:
            if s:
                os.makedirs(os.path.dirname(os.path.join(DST, m.replace(".", "/") + ".lean")), exist_ok=True)
                shutil.copyfile(s, os.path.join(DST, m.replace(".", "/") + ".lean"))
                copied += 1
                d = os.path.join(DST, m.replace(".", "/") + ".lean")
            else:
                missing.append(m)
                continue
        txt = open(d, encoding="utf-8", errors="replace").read()
        for tgt in IMP.findall(txt):
            if tgt.startswith("OAI") or tgt.startswith("ComparatorChallenges"):
                if tgt not in seen:
                    stack.append(tgt)
    print(f"closure={len(seen)} copied={copied} missing={len(missing)}")
    for x in missing[:20]:
        print("  MISSING:", x)
    return 0 if not missing else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
