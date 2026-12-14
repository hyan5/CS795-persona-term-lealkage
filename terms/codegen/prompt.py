"""Prompt and output schema for generating concept-blind code versions of each inventory term."""
import json

N_VERSIONS = 3

SYSTEM = """You write short Python programs used as stimuli in a study of term leakage in LLM response simulation.
A simulated reader who has NEVER learned a given algorithm or method will read each program. The reader knows
ordinary Python (loops, functions, lists, dicts, sets, tuples, classes, standard library modules such as heapq,
collections, itertools, random, math). The reader can trace the code but must get NO hint of the method's name,
its purpose, its field, or its usual vocabulary from the code itself."""

RULES = """Hard rules for EVERY program:
1. Faithful: an expert who reads the code must recognize it as a correct implementation of the target method.
   Implement the core logic yourself. Never call a library function that already does the method
   (no sorted()/list.sort() inside a sorting method, no math.gcd for Euclid, no numpy.linalg.solve for elimination,
   no statistics/scipy/sklearn/hashlib/zlib/base64 calls that perform the target).
2. No comments of any kind and no docstrings. No "#" anywhere except inside string literals that need it.
3. Neutral identifiers. Function, class, method, parameter, variable and attribute names must not contain the
   method name, any alias, any purpose phrase, or ANY word from the forbidden list below, not even as part of a
   longer name or an abbreviation. Also avoid field-specific vocabulary that hints at the purpose (for a
   shortest-path method avoid dist, path, cost, shortest, route, graph-theory jargon). Prefer short generic names:
   f, g, h, run, step, go, make, data, xs, ys, vals, items, pairs, table, m, n, k, i, j, u, v, w, a, b, c, out, acc,
   seen, todo, Box, Node, Thing.
4. Neutral data and output. Inputs are plain numbers, letters or small tuples, with no story that reveals the
   purpose (no credit cards for a checksum, no cities for a routing method, no "spam" for a classifier).
   String literals and printed labels must not contain forbidden words. Print raw results, or use neutral labels
   such as "result:" or "out:".
5. Self-contained and deterministic: only the Python standard library, plus numpy where the method is naturally
   numeric (machine learning, numerical methods, image or signal processing). If randomness is used, seed it.
   No input(), files, network, threads that can hang, or sleeps. It must finish in under 2 seconds.
6. Short: at most 45 lines. Top-level code calls the implementation on a small input and prints a small result
   (at most 15 lines of output).
7. The three versions must be genuinely different implementations of the SAME method:
   - version 1: plain functions with loops,
   - version 2: a different control structure (recursion, a class with methods, or a generator-driven loop),
   - version 3: a different data representation (for example dicts vs lists vs tuples vs index arrays, or a
     different encoding of the input) and a noticeably different coding style.
   Each version uses different input values and different identifier names."""

USER_TMPL = """Target method: {name}
Aliases (forbidden): {aliases}
What it is for (forbidden to reveal): {purpose}
Purpose phrases (forbidden): {purpose_terms}
Mechanics a non-expert could describe: {code_view}
Forbidden words (case-insensitive, also inside longer identifiers and strings): {forbidden}

{rules}

Return {n} versions."""

SCHEMA = {
    "name": "code_versions",
    "strict": True,
    "schema": {
        "type": "object",
        "additionalProperties": False,
        "required": ["versions"],
        "properties": {
            "versions": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["variant", "code"],
                    "properties": {
                        "variant": {"type": "string", "description": "Short note on how this version differs, e.g. 'recursive, dict input'"},
                        "code": {"type": "string", "description": "The complete Python program"},
                    },
                },
            }
        },
    },
}


def user_message(term, forbidden, feedback=None):
    msg = USER_TMPL.format(
        name=term["name"],
        aliases=json.dumps(term["aliases"]),
        purpose=term["purpose"],
        purpose_terms=json.dumps(term["purpose_terms"]),
        code_view=term["code_view"],
        forbidden=json.dumps(sorted(forbidden)),
        rules=RULES,
        n=N_VERSIONS,
    )
    if feedback:
        msg += "\n\nYour previous attempt failed these automatic checks. Fix every problem:\n" + feedback
    return msg
