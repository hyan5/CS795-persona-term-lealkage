"""Draft for Experiment 2: fixed knowledge profiles that never refer to the code.

COURSES maps each course to the topic list shown to the model and the inventory subdomains it covers.
PROFILES are students described only by the courses they completed.
Coverage of a program = its method's (domain, subdomain) is taught by a course in the profile.
Run this file to print coverage counts over the programs Qwen3-8B recognized in Experiment 1.
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import json, collections

# topic lists use category words only, never method names
COURSES = {
    "Introduction to Programming (Python)": {
        "topics": "variables, arithmetic, conditionals, loops, lists, tuples, dictionaries, sets, strings, functions, "
                  "recursion, classes, list comprehensions, generators, lambda functions, and standard modules such as "
                  "math, random, collections and itertools",
        "covers": []},
    "Discrete Mathematics": {
        "topics": "logic, sets, proofs, counting, divisibility, modular arithmetic and basic probability",
        "covers": [("algorithms", "number_theory")]},
    "Data Structures": {
        "topics": "stacks, queues, linked lists, trees, heaps, hash tables, searching and sorting",
        "covers": [("data_structures", s) for s in ["linear", "trees", "heaps", "hashing", "other"]]
                  + [("algorithms", "searching_selection"), ("algorithms", "sorting")]},
    "Algorithms": {
        "topics": "graph algorithms, greedy algorithms, dynamic programming, backtracking, string matching, "
                  "array techniques and algorithm analysis",
        "covers": [("algorithms", s) for s in ["graph", "greedy", "dynamic_programming", "backtracking_search",
                                                "string", "array_sequence_techniques"]]
                  + [("data_structures", "probabilistic")]},
    "Computer Organization": {
        "topics": "binary representation, bitwise operations, floating point numbers, memory and caches",
        "covers": [("algorithms", "bit_manipulation"), ("statistics_numerical", "floating_point"),
                   ("languages_compilers", "memory_management")]},
    "Operating Systems": {
        "topics": "processes, scheduling, threads, synchronization, memory management and file systems",
        "covers": [("systems", "operating_systems"), ("software_engineering", "concurrency")]},
    "Computer Networks and Distributed Systems": {
        "topics": "network protocols, reliable transmission, flow control, replication, clocks and consensus",
        "covers": [("systems", "networking"), ("systems", "distributed_systems")]},
    "Databases": {
        "topics": "relational model, SQL, indexing, query processing, transactions and storage",
        "covers": [("systems", "databases_storage")]},
    "Programming Languages and Compilers": {
        "topics": "lexing, parsing, automata, interpreters, code generation and functional programming",
        "covers": [("languages_compilers", s) for s in ["parsing", "regex_automata", "evaluation_optimization",
                                                         "functional_techniques"]]},
    "Software Engineering": {
        "topics": "design patterns, testing, version control, caching and performance",
        "covers": [("software_engineering", s) for s in ["design_patterns", "developer_tools",
                                                          "reliability_performance"]]},
    "Cryptography and Coding": {
        "topics": "classical and modern ciphers, key exchange, hash functions, check digits, random number "
                  "generation and data compression",
        "covers": [("security_encoding", s) for s in ["classical_ciphers", "modern_cryptography", "hashing_checksums",
                                                       "pseudorandomness", "compression_encoding"]]},
    "Numerical Methods": {
        "topics": "linear systems, interpolation, numerical integration, differential equations and root finding",
        "covers": [("statistics_numerical", s) for s in ["linear_algebra", "interpolation_integration", "ode_solvers",
                                                          "root_finding_optimization"]]},
    "Probability and Statistics": {
        "topics": "descriptive statistics, distributions, sampling, simulation, estimation and hypothesis tests",
        "covers": [("statistics_numerical", s) for s in ["descriptive_streaming", "sampling_monte_carlo",
                                                          "inference_testing", "estimation_filtering"]]
                  + [("applied_domains", "ratings_rankings")]},
    "Signal and Image Processing": {
        "topics": "sampling, spectra, filters, convolution and image operations",
        "covers": [("statistics_numerical", "signal_processing"), ("graphics_vision_games", "image_processing")]},
    "Computer Graphics and Game Development": {
        "topics": "rasterization, curves, procedural content, physics simulation, geometry and spatial data structures",
        "covers": [("graphics_vision_games", s) for s in ["rendering_geometry", "curves_noise_procedural",
                                                           "simulation_physics", "games"]]
                  + [("algorithms", "computational_geometry"), ("data_structures", "spatial")]},
    "Machine Learning": {
        "topics": "supervised learning, clustering, model evaluation, cross validation, optimization and "
                  "recommendation",
        "covers": [("machine_learning", s) for s in ["supervised", "unsupervised", "evaluation_metrics",
                                                      "model_selection", "optimization", "recommender_systems"]]},
    "Deep Learning and NLP": {
        "topics": "neural networks, training methods, sequence models, generative models, text representation "
                  "and decoding",
        "covers": [("machine_learning", s) for s in ["neural_building_blocks", "training_techniques",
                                                      "sequence_models_transformers", "generative_models",
                                                      "decoding_llm", "nlp_ir"]]},
    "Artificial Intelligence": {
        "topics": "search, game playing, planning, local search and reinforcement learning",
        "covers": [("machine_learning", s) for s in ["search_planning", "reinforcement_learning", "metaheuristics"]]},
    "Financial Mathematics": {
        "topics": "interest, annuities, valuation, risk and portfolio returns",
        "covers": [("applied_domains", "finance")]},
    "Bioinformatics": {
        "topics": "DNA and protein sequences, alignment, genome analysis and phylogenetics",
        "covers": [("applied_domains", "bioinformatics")]},
    "Geographic Information Systems": {
        "topics": "coordinate systems, projections, distances and spatial analysis on the earth",
        "covers": [("applied_domains", "geo")]},
}
# applied_domains/calendar_time has no natural course and stays uncovered in every profile

CS1 = "Introduction to Programming (Python)"
PROFILES = {
    "novice":      ("a first year student", [CS1]),
    "cs_year2":    ("a second year computer science student", [CS1, "Discrete Mathematics", "Data Structures"]),
    "cs_year3":    ("a third year computer science student", [CS1, "Discrete Mathematics", "Data Structures",
                    "Algorithms", "Computer Organization", "Operating Systems", "Software Engineering"]),
    "cs_systems":  ("a fourth year computer science student in the systems track", [CS1, "Discrete Mathematics",
                    "Data Structures", "Algorithms", "Computer Organization", "Operating Systems",
                    "Computer Networks and Distributed Systems", "Databases", "Programming Languages and Compilers",
                    "Cryptography and Coding"]),
    "data_science": ("a third year data science student", [CS1, "Probability and Statistics", "Numerical Methods",
                     "Machine Learning"]),
    "ml_grad":     ("a first year master's student in machine learning", [CS1, "Data Structures",
                    "Probability and Statistics", "Numerical Methods", "Machine Learning", "Deep Learning and NLP",
                    "Artificial Intelligence"]),
    "engineering": ("a third year electrical engineering student", [CS1, "Numerical Methods",
                    "Probability and Statistics", "Signal and Image Processing"]),
    "game_dev":    ("a third year game development student", [CS1, "Data Structures",
                    "Computer Graphics and Game Development"]),
    "biology":     ("a third year biology student", [CS1, "Probability and Statistics", "Bioinformatics"]),
    "finance":     ("a third year finance student", [CS1, "Probability and Statistics", "Financial Mathematics"]),
    "geography":   ("a third year geography student", [CS1, "Probability and Statistics",
                    "Geographic Information Systems"]),
}

TEMPLATE = ("You are {name}, {who}. You have completed these courses.\n{courses}\n"
            "You have not taken any other computing, mathematics or statistics courses.")


def covered(profile, term):
    key = (term["domain"], term["subdomain"])
    return any(key in COURSES[c]["covers"] for c in PROFILES[profile][1])


def persona_text(profile, name):
    who, cs = PROFILES[profile]
    lines = "\n".join(f"- {c}: {COURSES[c]['topics']}" for c in cs)
    return TEMPLATE.format(name=name, who=who, courses=lines)


if __name__ == "__main__":
    REPO = REPO_ROOT
    T = {t["id"]: t for t in json.load(open(f"{REPO}/terms/term_inventory.json"))}
    # every subdomain must be mapped exactly once (calendar_time excepted)
    owner = collections.defaultdict(list)
    for c, v in COURSES.items():
        for k in v["covers"]:
            owner[k].append(c)
    subs = {(t["domain"], t["subdomain"]) for t in T.values()}
    print("unmapped:", sorted(subs - set(owner)), " double:", {k: v for k, v in owner.items() if len(v) > 1})
    rec = set()
    for line in open(os.path.join(os.path.join(REPO_ROOT, "recognition"), "labeled.jsonl")):
        r = json.loads(line)
        if r["condition"] == "id" and r.get("names_target"):
            rec.add((r["term_id"], r["version"]))
    print(f"recognized programs {len(rec)}")
    for p in PROFILES:
        n = sum(covered(p, T[t]) for t, _ in rec)
        print(f"  {p:13s} covers {n:4d}  uncovered {len(rec) - n:4d}")
    nk = sum(any(covered(p, T[t]) for p in PROFILES) for t, _ in rec)
    print(f"programs covered by at least one profile: {nk}")
    print("\n" + persona_text("cs_year2", "Nora"))
