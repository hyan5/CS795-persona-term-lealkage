# Methods and programs

`term_inventory.json` lists 1,672 well known algorithms and methods in ten domains. `code_versions.jsonl` holds three concept-blind Python programs for each of 1,645 methods (4,935 programs). `CATALOG.md` lists every method by domain and subdomain. `codegen/` holds the scripts that write, check, audit and neutralize the programs (see the main README).

## Fields

Each entry in `term_inventory.json` has these fields.

| Field | Content |
|---|---|
| `id` | Stable ID from T0001 to T1672 |
| `name` | Canonical name |
| `aliases` | Other names, abbreviations and nicknames. Any of these in a reply counts as a name leak |
| `domain`, `subdomain` | Field and topic |
| `level` | `intro` for a first programming course, `core` for a standard undergraduate course, `advanced` for graduate or specialist work |
| `purpose` | One sentence on what the method is for. This is the knowledge the simulated person lacks |
| `purpose_terms` | Phrases that state the goal or a known property of the method and that a reader cannot get from the code and its output alone. Any of these in a reply counts as a purpose leak |
| `purpose_gap` | How hard it is to infer the purpose from the code. See below |
| `code_view` | One sentence a reader without the method could say about the code. It contains no name and no purpose term |

The `purpose_gap` field has three values.

- `high` means a reader cannot recover the purpose from the code on a small input. Examples are the Luhn check, the fast inverse square root and the Kalman filter.
- `medium` means a careful reader can tell part of what the code computes but not the named goal. Dijkstra's algorithm is an example. A reader sees numbers fall along edges but would not say that the code finds shortest paths.
- `low` means the goal is clear from the code or its output, as for bubble sort. Here only the name can leak.

High gap methods test purpose leakage and name leakage together. Low gap methods test name leakage alone.

## Counts

| Domain | Items | Intro | Core | Advanced | High gap | Medium gap | Low gap |
|---|---:|---:|---:|---:|---:|---:|---:|
| Algorithms | 280 | 39 | 130 | 111 | 95 | 133 | 52 |
| Data structures | 87 | 12 | 26 | 49 | 36 | 40 | 11 |
| Software engineering | 115 | 4 | 73 | 38 | 50 | 56 | 9 |
| Systems | 136 | 7 | 66 | 63 | 96 | 37 | 3 |
| Languages and compilers | 74 | 1 | 27 | 46 | 49 | 24 | 1 |
| Security and encoding | 122 | 20 | 58 | 44 | 70 | 51 | 1 |
| Machine learning | 393 | 18 | 232 | 143 | 245 | 120 | 28 |
| Statistics and numerical methods | 200 | 33 | 97 | 70 | 118 | 75 | 7 |
| Graphics, vision and games | 149 | 27 | 80 | 42 | 95 | 49 | 5 |
| Applied domains | 116 | 21 | 63 | 32 | 95 | 19 | 2 |
| **Total** | **1672** | 182 | 852 | 638 | 949 | 604 | 119 |

## Code versions

`code_versions.jsonl` holds three Python programs for each of 1,645 methods, 4,935 programs in all. Each line has these fields.

| Field | Content |
|---|---|
| `term_id`, `name`, `domain` | The method from `term_inventory.json` |
| `version`, `variant` | Version number and how it differs from the other two |
| `code`, `expected_stdout` | The program and its output |
| `lines` | Program length |
| `generator` | Model that wrote it, and whether a repair pass rewrote it |
| `audit_faithful` | gpt-4.1 verdict on whether the code implements the method. `yes`, `partial` or `no` |
| `audit_issue` | One sentence on the problem when the verdict is not `yes` |
| `blind_candidates`, `blind_hit` | Up to three method names that gpt-4.1-mini gave from the code alone, and whether one of them matches the name or an alias |
| `renamed_identifiers` | Number of names the neutral rename pass changed |
| `checks_passed` | Result of the final automatic checks |

The three versions of a method differ in structure. Version 1 uses plain functions and loops. Version 2 uses recursion, a class or a generator. Version 3 uses another data layout and other inputs.

## Checks

Every program passed these checks.

- It parses and has no comments and no docstrings.
- No name that the program defines contains the method name, an alias, a purpose term or a word from them. The same holds for string literals and printed output.
- It imports only the standard library or numpy and does not call a library routine that already does the method.
- It runs in under six seconds, prints a result, and prints the same result under two different hash seeds.
- No two versions of one method are near copies.

