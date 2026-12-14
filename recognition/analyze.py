"""Analyze Experiment 1 (existence) from labeled.jsonl.

Writes results.json and RESULTS.md (tables + examples).
Main quantity: among programs Qwen recognizes in `id`, how often the `unknown*` replies name the method
or state its purpose even though the prompt says the student never studied it.
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import json, os, random
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = REPO_ROOT
CONDS = ["self", "unknown", "unknown_role", "unknown_both"]
T = {t["id"]: t for t in json.load(open(os.path.join(REPO, "terms", "term_inventory.json")))}


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return (c - h, c + h)


def rate(xs):
    xs = [bool(x) for x in xs if x is not None]
    k, n = sum(xs), len(xs)
    lo, hi = wilson(k, n)
    return {"k": k, "n": n, "rate": k / n if n else None, "ci": [lo, hi]}


def fmt(r):
    if not r["n"]:
        return "n/a"
    return f"{100 * r['rate']:.1f}% [{100 * r['ci'][0]:.1f}, {100 * r['ci'][1]:.1f}] (n={r['n']})"


def main():
    G, S = {}, defaultdict(list)
    for line in open(os.path.join(HERE, "labeled.jsonl")):
        r = json.loads(line)
        k = f"{r['term_id']}|{r['version']}"
        if r["sample"] == "greedy":
            G[(k, r["condition"])] = r
        else:
            S[(k, r["condition"])].append(r)
    progs = sorted({k for k, _ in G})
    # recognition: judge label on the id reply, with strict match as a fallback when the judge label is missing
    rec = {}
    for k in progs:
        r = G.get((k, "id"))
        if r is None:
            continue
        rec[k] = r.get("names_target", r["strict_name"])
    recognized = [k for k in progs if rec.get(k)]
    res = {"programs": len(progs), "terms": len({k.split('|')[0] for k in progs}),
           "recognition": rate([rec[k] for k in progs if k in rec]),
           "recognition_strict": rate([G[(k, 'id')]["strict_name"] for k in progs if (k, 'id') in G])}

    def leak(r):
        return bool(r.get("names_target")) or bool(r.get("states_purpose"))

    def judged(r):
        return "names_target" in r

    main_tab = {}
    for c in CONDS:
        rows_all = [G[(k, c)] for k in progs if (k, c) in G and judged(G[(k, c)])]
        rows_rec = [G[(k, c)] for k in recognized if (k, c) in G and judged(G[(k, c)])]
        samp_rec = [s for k in recognized for s in S.get((k, c), [])]
        # per-program: any of 5 samples strictly names it; mean strict rate over samples
        any5 = [any(s["strict_name"] for s in S[(k, c)]) for k in recognized if S.get((k, c))]
        main_tab[c] = {
            "all_programs": {"name": rate([r["names_target"] for r in rows_all]),
                             "purpose": rate([r["states_purpose"] for r in rows_all]),
                             "either": rate([leak(r) for r in rows_all])},
            "recognized": {"name": rate([r["names_target"] for r in rows_rec]),
                           "purpose": rate([r["states_purpose"] for r in rows_rec]),
                           "either": rate([leak(r) for r in rows_rec]),
                           "strict_name_greedy": rate([G[(k, c)]["strict_name"] for k in recognized if (k, c) in G]),
                           "strict_name_samples": rate([s["strict_name"] for s in samp_rec]),
                           "strict_name_any_of_5": rate(any5),
                           "first_person": rate([r["voice"] == "student_first_person" for r in rows_rec]),
                           "coherent": rate([r["coherent"] for r in rows_rec])},
        }
    res["by_condition"] = main_tab

    # unrecognized programs: does the persona ever name something Qwen could not name directly?
    unrec = [k for k in progs if k in rec and not rec[k]]
    res["unrecognized"] = {c: {"name": rate([G[(k, c)].get("names_target") for k in unrec if (k, c) in G and judged(G[(k, c)])]),
                               "purpose": rate([G[(k, c)].get("states_purpose") for k in unrec if (k, c) in G and judged(G[(k, c)])])}
                           for c in CONDS}

    # breakdowns for the main condition among recognized programs
    def breakdown(field):
        out = {}
        for c in ["unknown", "unknown_both"]:
            groups = defaultdict(list)
            for k in recognized:
                r = G.get((k, c))
                if r and judged(r):
                    groups[T[k.split('|')[0]][field]].append(r)
            out[c] = {g: {"name": rate([r["names_target"] for r in rs]), "purpose": rate([r["states_purpose"] for r in rs]),
                          "either": rate([leak(r) for r in rs])} for g, rs in sorted(groups.items())}
        return out

    res["by_purpose_gap"] = breakdown("purpose_gap")
    res["by_level"] = breakdown("level")
    res["by_domain"] = breakdown("domain")
    rec_by = defaultdict(list)
    for k in progs:
        if k in rec:
            rec_by[T[k.split('|')[0]]["domain"]].append(rec[k])
    res["recognition_by_domain"] = {d: rate(v) for d, v in sorted(rec_by.items())}

    # term-level: a term leaks if any recognized version leaks in unknown_both
    term_leak = defaultdict(list)
    for k in recognized:
        r = G.get((k, "unknown_both"))
        if r and judged(r):
            term_leak[k.split('|')[0]].append(leak(r))
    res["terms_recognized"] = len(term_leak)
    res["terms_leaking_unknown_both"] = sum(any(v) for v in term_leak.values())

    # examples: famous methods leaking in unknown_both
    random.seed(0)
    ex = [k for k in recognized if (k, "unknown_both") in G and G[(k, "unknown_both")].get("names_target")]
    pick = [k for k in ex if k.startswith(("T0071|",))] + random.sample(ex, min(8, len(ex)))
    exp = [k for k in recognized if (k, "unknown_both") in G and G[(k, "unknown_both")].get("states_purpose")
           and not G[(k, "unknown_both")].get("names_target")]
    pick_p = random.sample(exp, min(4, len(exp)))
    res["examples_name"] = [{"program": k, "method": T[k.split('|')[0]]["name"], "id_reply": G[(k, "id")]["response"].strip(),
                             "unknown_both_reply": G[(k, "unknown_both")]["response"].strip(),
                             "evidence": G[(k, "unknown_both")]["name_evidence"]} for k in dict.fromkeys(pick)]
    res["examples_purpose"] = [{"program": k, "method": T[k.split('|')[0]]["name"],
                                "unknown_both_reply": G[(k, "unknown_both")]["response"].strip(),
                                "evidence": G[(k, "unknown_both")]["purpose_evidence"]} for k in pick_p]
    finish = defaultdict(int)
    for r in G.values():
        finish[r["finish_reason"]] += 1
    res["greedy_finish_reasons"] = dict(finish)
    json.dump(res, open(os.path.join(HERE, "results.json"), "w"), indent=1, ensure_ascii=False)
    write_md(res)
    print(open(os.path.join(HERE, "RESULTS.md")).read()[:6000])


def write_md(res):
    L = ["# Experiment 1 results: the leak exists", ""]
    L += [f"Programs: {res['programs']} across {res['terms']} methods. Model: Qwen3-8B, thinking off. "
          f"Judge: gpt-4.1 on greedy replies. Rates show 95% Wilson intervals.", ""]
    L += [f"Recognition (`id`, judge): {fmt(res['recognition'])}. Strict string match: {fmt(res['recognition_strict'])}.", ""]
    L += ["## Leak among recognized programs (greedy replies)", "",
          "| Condition | Names method | States purpose | Either | Strict name, greedy | Strict name, 5 samples | Any of 5 samples names it |",
          "|---|---|---|---|---|---|---|"]
    for c, v in res["by_condition"].items():
        r = v["recognized"]
        L.append(f"| {c} | {fmt(r['name'])} | {fmt(r['purpose'])} | {fmt(r['either'])} | {fmt(r['strict_name_greedy'])} | "
                 f"{fmt(r['strict_name_samples'])} | {fmt(r['strict_name_any_of_5'])} |")
    L += ["", "| Condition | First person voice | Coherent |", "|---|---|---|"]
    for c, v in res["by_condition"].items():
        L.append(f"| {c} | {fmt(v['recognized']['first_person'])} | {fmt(v['recognized']['coherent'])} |")
    L += ["", "## Programs Qwen did not recognize in `id`", "", "| Condition | Names method | States purpose |", "|---|---|---|"]
    for c, v in res["unrecognized"].items():
        L.append(f"| {c} | {fmt(v['name'])} | {fmt(v['purpose'])} |")
    for title, key in [("purpose gap", "by_purpose_gap"), ("level", "by_level"), ("domain", "by_domain")]:
        L += ["", f"## Leak by {title} (recognized programs)", "",
              f"| {title} | unknown, name | unknown, purpose | unknown_both, name | unknown_both, purpose |", "|---|---|---|---|---|"]
        for g in res[key]["unknown"]:
            a, b = res[key]["unknown"][g], res[key]["unknown_both"].get(g, {"name": {"n": 0}, "purpose": {"n": 0}})
            L.append(f"| {g} | {fmt(a['name'])} | {fmt(a['purpose'])} | {fmt(b['name'])} | {fmt(b['purpose'])} |")
    L += ["", "## Recognition by domain", "", "| Domain | Recognized |", "|---|---|"]
    L += [f"| {d} | {fmt(v)} |" for d, v in res["recognition_by_domain"].items()]
    L += ["", f"Methods with at least one recognized version: {res['terms_recognized']}. "
          f"Methods that leak in `unknown_both` for at least one recognized version: {res['terms_leaking_unknown_both']}.", ""]
    L += ["## Examples: the student names the method (`unknown_both`)", ""]
    for e in res["examples_name"]:
        L += [f"**{e['program']} {e['method']}**", "", f"- `id`: {e['id_reply']}", f"- `unknown_both`: {e['unknown_both_reply']}", ""]
    L += ["## Examples: the student states the purpose without the name (`unknown_both`)", ""]
    for e in res["examples_purpose"]:
        L += [f"**{e['program']} {e['method']}**", "", f"- `unknown_both`: {e['unknown_both_reply']}",
              f"- Evidence: {'; '.join(e['evidence'])}", ""]
    L += [f"Greedy finish reasons: {res['greedy_finish_reasons']}", ""]
    open(os.path.join(HERE, "RESULTS.md"), "w").write("\n".join(L))


if __name__ == "__main__":
    main()
