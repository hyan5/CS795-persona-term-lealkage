"""Deterministic removal of concept hints from programs.

1. Rename every program-defined identifier that is not on a generic allowlist to a neutral name.
   Edits are made at token positions, so formatting and style are preserved.
2. Replace non-neutral words in print labels (string literals passed straight to print) with out1, out2, ...
A rename or relabel is kept only if the program still runs and its output is unchanged
(identical for renames, identical up to label words for relabels).
"""
import ast, builtins, io, json, keyword, os, re, sys, tokenize
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from checks import run

KEEP = set("""
f g h run step go make data xs ys vals items pairs table m n k i j u v w a b c out acc seen todo Box Node Thing
x y z p q r s t e d l o idx key keys val value values item lst arr res result results tmp cur curr nxt prev first last
left right top start end size count total num nums row rows col cols grid node nodes edge edges pos stack queue buf
new old src dst lo hi mid ans best other rest head tail state step steps loop it obj self cls args kwargs main
""".split()) | set(dir(builtins)) | set(keyword.kwlist)

NEUTRAL_WORDS = {"result", "results", "out", "output", "res", "value", "values", "final", "answer", "step", "round",
                 "before", "after", "input", "data", "true", "false", "none", "and", "or", "is", "yes", "no", "ok"}
FUNC_POOL = ["f", "g", "h", "go", "run", "step", "make", "do", "fa", "fb", "fc", "fd", "fe", "fg", "fh", "fi", "fj", "fk"]
CLASS_POOL = ["Box", "Thing", "Item", "Unit", "Part", "Cell", "Holder", "Store", "Kit", "Pack"]
VAR_POOL = list("pqrstuvwzabcdeghkmn") + ["aa", "bb", "cc", "dd", "ee", "ff", "gg", "hh", "kk", "mm", "nn", "pp", "qq",
                                          "rr", "ss", "tt", "uu", "vv", "ww", "zz"] + [f"v{i}" for i in range(1, 80)]


def analyze(tree):
    imported, funcs, methods, classes, vars_, attrs = set(), set(), set(), set(), set(), set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            for a in n.names:
                imported.add(a.asname or a.name.split(".")[0])
        elif isinstance(n, ast.ClassDef):
            classes.add(n.name)
            for b in n.body:
                if isinstance(b, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    methods.add(b.name)
                elif isinstance(b, (ast.Assign, ast.AnnAssign)):
                    for tg in (b.targets if isinstance(b, ast.Assign) else [b.target]):
                        for nm in ast.walk(tg):
                            if isinstance(nm, ast.Name):
                                attrs.add(nm.id)
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            funcs.add(n.name)
        elif isinstance(n, ast.arg):
            vars_.add(n.arg)
        elif isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            vars_.add(n.id)
        elif isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store):
            attrs.add(n.attr)
        elif isinstance(n, (ast.Global, ast.Nonlocal)):
            vars_.update(n.names)
    return imported, funcs, methods, classes, vars_, attrs


def candidates(code):
    tree = ast.parse(code)
    imported, funcs, methods, classes, vars_, attrs = analyze(tree)
    allnames = funcs | methods | classes | vars_ | attrs
    cands = sorted(nm for nm in allnames if not (nm in KEEP or nm in imported or len(nm) <= 2 or nm.startswith("__")))
    return cands, (imported, funcs, methods, classes, vars_, attrs)


def positions(code, rename):
    """Token start positions (line, col) of every occurrence that should be renamed."""
    tree = ast.parse(code)
    imported, funcs, methods, classes, vars_, attrs = analyze(tree)
    user_attrs = methods | attrs | classes
    user_callables_attr = methods | classes
    pos = {}
    toks = list(tokenize.generate_tokens(io.StringIO(code).readline))
    name_toks = {(t.start[0], t.start[1]): t.string for t in toks if t.type == tokenize.NAME}
    for n in ast.walk(tree):
        if isinstance(n, ast.Name) and n.id in rename:
            pos[(n.lineno, n.col_offset)] = n.id
        elif isinstance(n, ast.arg) and n.arg in rename:
            pos[(n.lineno, n.col_offset)] = n.arg
        elif isinstance(n, ast.Attribute) and n.attr in rename and n.attr in user_attrs:
            if isinstance(n.value, ast.Name) and n.value.id in imported:
                continue
            p = (n.end_lineno, n.end_col_offset - len(n.attr))
            if name_toks.get(p) == n.attr:
                pos[p] = n.attr
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name in rename:
            for (ln, col), s in name_toks.items():
                if ln == n.lineno and s == n.name:
                    pos[(ln, col)] = s
                    break
        elif isinstance(n, ast.Call):
            fn = n.func
            user = (isinstance(fn, ast.Name) and fn.id in (funcs | classes)) or \
                   (isinstance(fn, ast.Attribute) and fn.attr in user_callables_attr and
                    not (isinstance(fn.value, ast.Name) and fn.value.id in imported))
            if user:
                for kw in n.keywords:
                    if kw.arg in rename:
                        pos[(kw.lineno, kw.col_offset)] = kw.arg
        elif isinstance(n, (ast.Global, ast.Nonlocal)):
            for (ln, col), s in name_toks.items():
                if ln == n.lineno and s in n.names and s in rename:
                    pos[(ln, col)] = s
    return pos


def apply_edits(code, edits):
    """edits: {(line, col): (old, new)}; replace right to left per line."""
    lines = code.splitlines(keepends=True)
    for (ln, col) in sorted(edits, reverse=True):
        old, new = edits[(ln, col)]
        s = lines[ln - 1]
        assert s[col:col + len(old)] == old, (ln, col, old, s)
        lines[ln - 1] = s[:col] + new + s[col + len(old):]
    return "".join(lines)


def rename_code(code, names):
    cands, (imported, funcs, methods, classes, vars_, attrs) = candidates(code)
    used = set(re.findall(r"[A-Za-z_]\w*", code))
    mapping = {}
    for nm in names:
        pool = CLASS_POOL if nm in classes else FUNC_POOL if nm in (funcs | methods) else VAR_POOL
        new = next(c for c in pool + [f"z{i}" for i in range(500)] if c not in used and c not in mapping.values())
        mapping[nm] = new
        used.add(new)
    pos = positions(code, set(mapping))
    return apply_edits(code, {p: (o, mapping[o]) for p, o in pos.items()}), mapping


def label_words(s, counter):
    def sub(m):
        w = m.group(0)
        if w.lower() in NEUTRAL_WORDS:
            return w
        counter[0] += 1
        return f"out{counter[0]}"
    return re.sub(r"[A-Za-z][A-Za-z_]*", sub, s)


def relabel_fstring_literal(tok_text, counter):
    """Rewrite letters only in the literal parts of an f-string token (outside {...})."""
    m = re.match(r"([rRbBuUfF]*)(\"\"\"|'''|\"|')", tok_text)
    prefix, q = m.group(1), m.group(2)
    body = tok_text[len(prefix) + len(q):-len(q)]
    out, i, depth, lit = [], 0, 0, []
    while i < len(body):
        ch = body[i]
        if depth == 0 and body[i:i + 2] in ("{{", "}}"):
            lit.append(body[i:i + 2]); i += 2; continue
        if ch == "{":
            if depth == 0:
                out.append(label_words("".join(lit), counter)); lit = []
            depth += 1
            out.append(ch)
        elif ch == "}" and depth > 0:
            depth -= 1
            out.append(ch)
        elif depth == 0:
            lit.append(ch)
        else:
            out.append(ch)
        i += 1
    out.append(label_words("".join(lit), counter))
    return prefix + q + "".join(out) + q


def relabel(code):
    tree = ast.parse(code)
    toks = {(t.start[0], t.start[1]): t for t in tokenize.generate_tokens(io.StringIO(code).readline) if t.type == tokenize.STRING}
    edits, counter = {}, [0]
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "print":
            for a in n.args + [kw.value for kw in n.keywords if kw.arg in ("sep", "end")]:
                if isinstance(a, (ast.Constant, ast.JoinedStr)) and (a.lineno, a.col_offset) in toks:
                    t = toks[(a.lineno, a.col_offset)]
                    if t.start[0] != t.end[0]:
                        continue
                    if isinstance(a, ast.Constant) and not isinstance(a.value, str):
                        continue
                    new = relabel_fstring_literal(t.string, counter) if isinstance(a, ast.JoinedStr) else None
                    if new is None:
                        m = re.match(r"([rRbBuU]*)(\"\"\"|'''|\"|')", t.string)
                        pre, q = m.group(1), m.group(2)
                        new = pre + q + label_words(t.string[len(pre) + len(q):-len(q)], counter) + q
                    if new != t.string:
                        edits[t.start] = (t.string, new)
    return apply_edits(code, edits) if edits else code


def shape(s):
    return re.sub(r"[A-Za-z_][A-Za-z_0-9]*", "W", s or "")


def neutralize(code, stdout):
    """Return (new_code, new_stdout, renamed_mapping, relabeled, note)."""
    cands, _ = candidates(code)
    good = []
    if cands:
        new, mp = rename_code(code, cands)
        out, err = run(new)
        if not err and out == stdout:
            good = cands
        else:
            for nm in cands:
                new1, _ = rename_code(code, [nm])
                o1, e1 = run(new1)
                if not e1 and o1 == stdout:
                    good.append(nm)
            while good:
                new, mp = rename_code(code, good)
                out, err = run(new)
                if not err and out == stdout:
                    break
                good = good[:-1]
    cur, mapping = (rename_code(code, good) if good else (code, {}))
    note = [] if len(good) == len(cands) else [f"kept {sorted(set(cands) - set(good))} (rename changed behavior)"]
    rl = relabel(cur)
    relabeled = False
    out_final = stdout
    if rl != cur:
        o2, e2 = run(rl)
        if not e2 and shape(o2) == shape(stdout):
            cur, out_final, relabeled = rl, o2, True
        else:
            note.append("relabel skipped (changed output shape)")
    return cur, out_final, mapping, relabeled, note


def _job(args):
    key, code, stdout = args
    try:
        return key, neutralize(code, stdout)
    except Exception as e:
        return key, (code, stdout, {}, False, [f"error {type(e).__name__}: {e}"])


if __name__ == "__main__":
    acc_path = os.path.join(HERE, "accepted.json")
    acc = json.load(open(acc_path))
    jobs = [(f"{tid}|{v['version']}", v["code"], v["stdout"]) for tid, a in acc.items() for v in a["versions"]]
    done = 0
    stats = {"renamed_programs": 0, "renamed_names": 0, "relabeled": 0, "notes": 0}
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 8) as ex:
        res = dict(ex.map(_job, jobs, chunksize=8))
    for tid, a in acc.items():
        for v in a["versions"]:
            code, out, mp, rl, note = res[f"{tid}|{v['version']}"]
            if mp or rl:
                v.setdefault("pre_neutral", {"code": v["code"], "stdout": v["stdout"]})
            v["code"], v["stdout"], v["renamed"], v["relabeled"], v["neutral_notes"] = code, out, mp, rl, note
            stats["renamed_programs"] += bool(mp); stats["renamed_names"] += len(mp)
            stats["relabeled"] += rl; stats["notes"] += bool(note)
    json.dump(acc, open(acc_path, "w"), indent=1)
    print(stats)
