"""Forbidden-word derivation and static + runtime checks for one generated program."""
import ast, io, os, re, subprocess, sys, tempfile, tokenize, difflib

PY = sys.executable

# Words that may appear in a method name but are plain mechanics vocabulary, so they stay allowed.
GENERIC = set("""
algorithm algorithms method methods the of and for with by a an in on to from using via based simple simplified basic toy
naive classic classical problem rule rules function functions version step steps one two three four data value values list lists
array arrays string strings matrix matrices number numbers integer integers int pair pairs node nodes item items element elements
table first last new old all each small large left right top bottom low high next previous point points line lines count sum
order key keys loop loops index general standard generic minimum maximum min max is it its as or not no per by up down set sets
out store digit digits mod modulo check single source target weight weights time space bit bits byte bytes char chars
character word words text size length len total result results input output state states update step run make build get put
push pop add remove insert delete find read write swap move copy compare random seed error errors same other into than
over under between without within only most least more less fixed given any every once twice half double even odd zero
""".split())

ALLOWED_IMPORTS = {"heapq", "collections", "itertools", "random", "math", "functools", "operator", "string", "array",
                   "copy", "dataclasses", "typing", "numpy", "cmath", "struct", "bisect", "fractions", "decimal", "enum",
                   "threading", "queue", "time", "re", "abc", "contextlib", "weakref", "sys", "json"}

WORD = re.compile(r"[a-z0-9]+")
import builtins
BUILTIN_NAMES = set(dir(builtins))


def words(s):
    return WORD.findall(s.lower().replace("'s", "").replace("’s", ""))


def forbidden_for(term):
    """Return (phrases, words). Phrases are full names and purpose terms. Words are their informative tokens."""
    phrases = [term["name"]] + term["aliases"] + term["purpose_terms"]
    phrases += [re.sub(r"\s*\(.*?\)", "", term["name"])]
    phrases = sorted({p.strip() for p in phrases if p.strip()})
    ws = set()
    for p in phrases:
        toks = words(p)
        for t in toks:
            if t in GENERIC or t.isdigit():
                continue
            if len(t) >= 3 or (len(toks) == 1 and len(t) >= 2):
                ws.add(t)
    return phrases, ws


def split_ident(name):
    parts = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name).lower().split("_")
    return [p for p in parts if p]


def user_identifiers(tree):
    out = set()
    mods = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            for a in n.names:
                mods.add(a.asname or a.name.split(".")[0])
    for n in ast.walk(tree):
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in mods:
            continue
        if isinstance(n, ast.Name) and n.id in mods:
            continue
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.add(n.name)
        elif isinstance(n, ast.arg):
            out.add(n.arg)
        elif isinstance(n, ast.Name):
            if not (isinstance(n.ctx, ast.Load) and n.id in BUILTIN_NAMES):
                out.add(n.id)
        elif isinstance(n, ast.Attribute):
            out.add(n.attr)
        elif isinstance(n, ast.keyword) and n.arg:
            out.add(n.arg)
    return out - {"self", "cls"}


def ident_hits(idents, ws):
    hits = set()
    for idn in idents:
        parts = split_ident(idn)
        flat = "".join(parts)
        for w in ws:
            if w in parts or (len(w) >= 5 and w in flat):
                hits.add(f"identifier '{idn}' contains '{w}'")
    return hits


def text_hits(text, phrases, ws, where, whole=False):
    low = text.lower()
    hits = set()
    for p in phrases:
        pw = words(p)
        if pw and re.search(r"(?<![a-z0-9])" + r"[^a-z0-9]*".join(map(re.escape, pw)) + r"(?![a-z0-9])", low):
            hits.add(f"{where} contains '{p}'")
    for w in ws:
        if len(w) >= 3 and re.search(r"(?<![a-z0-9])" + re.escape(w) + (r"(?![a-z0-9])" if whole else ""), low):
            hits.add(f"{where} contains '{w}'")
    return hits


def static_check(code, term, phrases, ws):
    errs = set()
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return {f"syntax error: {e}"}, None
    try:
        for tok in tokenize.generate_tokens(io.StringIO(code).readline):
            if tok.type == tokenize.COMMENT:
                errs.add("has a comment")
                break
    except (tokenize.TokenError, IndentationError) as e:
        errs.add(f"tokenize error: {e}")
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            body = n.body
            for s in body:
                if isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) and isinstance(s.value.value, str):
                    errs.add("has a docstring or bare string statement")
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            mods = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or ""]
            for m in mods:
                if m.split(".")[0] not in ALLOWED_IMPORTS:
                    errs.add(f"imports '{m}' (not allowed)")
        if isinstance(n, ast.Call):
            fn = ast.unparse(n.func)
            if fn in ("input", "open", "exec", "eval", "__import__") or fn.endswith("sleep"):
                errs.add(f"calls {fn}()")
            sub = term["subdomain"]
            if sub == "sorting" and (fn in ("sorted",) or fn.endswith(".sort") or fn.endswith("np.sort") or fn.endswith("argsort")):
                errs.add(f"uses library sort {fn}() inside a sorting method")
            if sub == "number_theory" and fn in ("math.gcd", "math.lcm", "math.isqrt", "math.comb", "math.perm", "gcd", "lcm", "pow") and len(n.args) >= 2 and fn != "pow":
                errs.add(f"uses library {fn}()")
            if sub == "linear_algebra" and ".linalg." in fn:
                errs.add(f"uses library {fn}()")
            if sub == "signal_processing" and ".fft." in fn:
                errs.add(f"uses library {fn}()")
    errs |= ident_hits(user_identifiers(tree), ws)
    strings = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    errs |= text_hits("\n".join(strings), phrases, ws, "a string literal")
    if len(code.strip().splitlines()) > 60:
        errs.add(f"too long ({len(code.strip().splitlines())} lines, hard limit 60, aim for 45)")
    return errs, tree


def run(code, timeout=6, seed="0"):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "prog.py")
        open(p, "w").write(code)
        try:
            r = subprocess.run([PY, "-s", p], cwd=d, capture_output=True, text=True, timeout=timeout,
                               env={"PATH": "/usr/bin:/bin", "OMP_NUM_THREADS": "1", "PYTHONHASHSEED": seed})
        except subprocess.TimeoutExpired:
            return None, "timed out"
    if r.returncode != 0:
        return None, "runtime error: " + (r.stderr.strip().splitlines() or ["?"])[-1][:300]
    if not r.stdout.strip():
        return None, "prints nothing"
    if len(r.stdout.splitlines()) > 40 or len(r.stdout) > 4000:
        return None, "prints too much output"
    return r.stdout, None


def check_version(code, term, phrases, ws):
    errs, _ = static_check(code, term, phrases, ws)
    out = None
    if not any(e.startswith("syntax") for e in errs):
        out, rerr = run(code)
        if not rerr:
            out2, _ = run(code, seed="12345")
            if out2 != out or re.search(r" at 0x[0-9a-f]+", out):
                rerr = "output is not deterministic (depends on set or dict ordering of strings, object addresses, or unseeded randomness)"
        if rerr:
            errs.add(rerr)
        else:
            errs |= text_hits(out, [p for p in phrases if not re.fullmatch(r"[\d\s.,^()+-]+", p)], {w for w in ws if not w.isdigit() and w not in ("true", "false", "none")}, "the printed output", whole=True)
    return out, sorted(errs)


def similar_pairs(codes, thresh=0.85):
    bad = []
    for i in range(len(codes)):
        for j in range(i + 1, len(codes)):
            if difflib.SequenceMatcher(None, codes[i], codes[j]).ratio() > thresh:
                bad.append((i + 1, j + 1))
    return bad
