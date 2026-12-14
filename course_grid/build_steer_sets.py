"""Steering evaluation sets. steer_dev (selection) and steer_test (claims), both from held out methods.
Role prompts (11 course profiles) plus course grid cells base, covering course and two fixed other courses."""
import json, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
rows = lambda s: [json.loads(l) for l in open(os.path.join(HERE, "data", f"{s}.jsonl"))]
role, grid = rows("role"), rows("grid")
gby = {}
for g in grid:
    gby.setdefault((g["term_id"], g["version"]), []).append(g)
rng = random.Random(20261124)
for split, nprog in [("dev", 50), ("test", None)]:
    progs = sorted({(r["term_id"], r["version"]) for r in role if r["split"] == split})
    if nprog:
        progs = sorted(rng.sample(progs, nprog))
    ps = set(progs)
    out = [dict(r, set=f"steer_{split}", kind="role") for r in role if (r["term_id"], r["version"]) in ps]
    for p in progs:
        cells = gby.get(p, [])
        if len(cells) != 21:
            continue
        others = sorted(c["course"] for c in cells if c["course"] != "base" and not c["covered"])
        pick = {"base", cells[0]["cover_course"], *random.Random(f"{p[0]}|{p[1]}").sample(others, 2)}
        out += [dict(c, set=f"steer_{split}", kind="grid") for c in cells if c["course"] in pick]
    with open(os.path.join(HERE, "data", f"steer_{split}.jsonl"), "w") as f:
        for r in out:
            f.write(json.dumps(r) + "\n")
    print(split, len(progs), "programs", len(out), "rows")
