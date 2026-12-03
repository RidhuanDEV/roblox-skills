"""Score a held-out file. Usage: python -B evals/router/score.py . evals/router/<file>.jsonl [-v]"""
import json
import sys
from collections import Counter
from pathlib import Path

repo = Path(sys.argv[1])
sys.path.insert(0, str(repo / "gamedev-router" / "scripts"))
from route_intent import classify, load_registry

reg = load_registry(repo / "gamedev-router")
av = {p.parent.name for p in repo.glob("gamedev-*/SKILL.md")}
ok, n, wrong, safe = Counter(), Counter(), [], 0
for i, l in enumerate(open(sys.argv[2], encoding="utf-8")):
    c = json.loads(l)
    r = classify(reg, av, query=c["query"])
    lang = c.get("lang") or ("en" if i < 20 else "id")
    skills = c.get("expect_skills")
    if skills is None:
        skills = (c["expect_skill"] or "").split("+")
    es, got = c["expect_status"], r["route"]["primary_skill"] if r["route"] else None
    if es == "routed":
        good = r["status"] == "routed" and got in skills
    elif es == "tasks":
        good = r["status"] == "clarify" and sorted(x["primary_skill"] or "" for x in r["tasks"]) == sorted(skills)
    elif es == "out_of_scope":
        good = r["status"] == "out_of_scope"
    else:
        good = r["status"] in ("shadow_owned", "clarify")
    key = (lang, c.get("class", es))
    n[key] += 1
    n[lang] += 1
    ok[key] += good
    ok[lang] += good
    if not good:
        unsafe = r["status"] == "routed"
        safe += not unsafe
        if unsafe or "-v" in sys.argv:
            wrong.append((("WRONG" if unsafe else "clarify"), es, skills, got, r["candidates"], c["query"]))
t = sum(v for k, v in ok.items() if isinstance(k, str))
print("total", t, "of", sum(v for k, v in n.items() if isinstance(k, str)), {k: f"{ok[k]}/{n[k]}" for k in n if isinstance(k, str)}, "safe misses", safe, "wrong", sum(w[0] == "WRONG" for w in wrong))
print({f"{k[0]}-{k[1]}": f"{ok[k]}/{n[k]}" for k in n if not isinstance(k, str)})
if "-v" in sys.argv:
    for w in wrong:
        print(*w)
