# Term inventory catalog

[Overview](README.md) · [JSON](term_inventory.json)

All 1672 methods, grouped by domain and subdomain. Click a domain to open it.

<details>
<summary><b>Algorithms</b> (280)</summary>

#### Sorting (29)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0001 | Bubble sort | intro | low | Sorts a list by repeatedly swapping adjacent out-of-order elements until no swaps are needed. |
| T0002 | Selection sort | intro | low | Sorts a list by repeatedly selecting the minimum remaining element and placing it at the front. |
| T0003 | Insertion sort | intro | low | Sorts a list by inserting each element into its correct place within the already sorted prefix. |
| T0004 | Merge sort | intro | low | Sorts a list in O(n log n) time by recursively sorting halves and merging the two sorted halves. |
| T0005 | Quicksort | intro | low | Sorts a list by partitioning around a pivot so smaller items go left and larger go right, then recursing on both sides. |
| T0006 | Heapsort | core | low | Sorts a list in O(n log n) time by building a binary max-heap and repeatedly moving its largest element to the end. |
| T0007 | Shellsort | core | low | Sorts a list by running insertion-style passes on elements a shrinking gap apart, ending with gap one. |
| T0008 | Counting sort | core | low | Sorts small nonnegative integers in linear time by counting occurrences of each value and rebuilding the list from the counts. |
| T0009 | Radix sort | core | low | Sorts integers digit by digit from the least significant digit using a stable per-digit distribution. |
| T0010 | Bucket sort | core | low | Sorts values spread over a range by scattering them into buckets, sorting each bucket, and concatenating. |
| T0011 | Cocktail shaker sort | intro | low | Sorts a list like bubble sort but alternates forward and backward passes so items move both ways faster. |
| T0012 | Comb sort | core | low | Improves bubble sort by comparing elements a shrinking gap apart, using a shrink factor of about 1.3. |
| T0013 | Gnome sort | intro | low | Sorts a list by stepping forward when neighbors are in order and swapping and stepping back when they are not. |
| T0014 | Odd-even transposition sort | core | low | A parallel-friendly sort that alternates comparing odd-indexed and even-indexed neighbor pairs until sorted. |
| T0015 | Pancake sort | core | low | Sorts a list using only prefix reversals, flipping the largest unsorted item to the front and then to its final place. |
| T0016 | Bitonic sort | advanced | low | A sorting network for power-of-two sizes that builds bitonic sequences and merges them, suited to parallel hardware. |
| T0017 | Cycle sort | advanced | low | Sorts in place with the minimum possible number of memory writes by rotating each cycle of the permutation into place. |
| T0018 | Bogosort | intro | low | A deliberately inefficient sort that shuffles the list randomly until it happens to be sorted. |
| T0019 | Dutch national flag algorithm | core | low | Partitions an array in one pass into items less than, equal to, and greater than a pivot value. |
| T0020 | Patience sorting | advanced | low | Sorts by dealing items onto piles, each on the leftmost pile whose top is not smaller, then merging the piles. |
| T0021 | Natural merge sort | advanced | low | A merge sort that detects existing ascending runs in the input and repeatedly merges adjacent runs. |
| T0022 | Stooge sort | core | low | A recursive joke sort that sorts the first two thirds, then the last two thirds, then the first two thirds again. |
| T0023 | Pigeonhole sort | core | low | Sorts items with a small key range by placing each into a hole indexed by its key and reading holes in order. |
| T0024 | Tree sort | core | low | Sorts items by inserting them into a binary search tree and reading them back with an in-order traversal. |
| T0025 | Strand sort | advanced | low | Sorts by repeatedly pulling an increasing subsequence out of the input and merging it into the output. |
| T0026 | Binary insertion sort | core | low | An insertion sort that uses binary search to find each element's insertion position in the sorted prefix. |
| T0027 | Bead sort | advanced | low | Sorts positive integers by simulating beads falling on vertical rods, as on an abacus. |
| T0028 | Sleep sort | intro | low | A joke sort that starts a timer per number and outputs each number when its timer of that length expires. |
| T0029 | Batcher odd-even merge sort | advanced | low | A sorting network that recursively sorts halves and merges them using comparators on odd and even subsequences. |

#### Searching selection (13)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0030 | Linear search | intro | low | Finds a target by checking each element in turn until it matches or the list ends. |
| T0031 | Binary search | intro | low | Finds a target in a sorted array in O(log n) time by repeatedly halving the search interval. |
| T0032 | Lower and upper bound search | core | medium | Finds the first position where a value can be inserted to keep a sorted list ordered, before or after equal items. |
| T0033 | Exponential search | core | low | Finds a target in a sorted, possibly unbounded array by doubling a bound until passing the target, then binary searching. |
| T0034 | Interpolation search | core | low | Searches sorted, uniformly distributed data by estimating the target's position from its value relative to the endpoints. |
| T0035 | Jump search | core | low | Searches a sorted array by jumping ahead in square-root-sized blocks and then scanning linearly within one block. |
| T0036 | Ternary search | core | medium | Finds the maximum or minimum of a unimodal function by repeatedly discarding a third of the interval. |
| T0037 | Quickselect | core | medium | Finds the k-th smallest element in expected linear time by partitioning around a pivot and recursing on one side. |
| T0038 | Median of medians | advanced | medium | Selects the k-th smallest element in worst-case linear time by choosing a pivot as the median of group medians. |
| T0039 | Binary search on the answer | core | medium | Finds the smallest feasible value of a parameter by binary searching over candidate answers with a monotone feasibility check. |
| T0040 | Fibonacci search | advanced | low | Searches a sorted array using Fibonacci numbers to split the range, needing only addition and subtraction for indexes. |
| T0041 | Floyd-Rivest algorithm | advanced | medium | Selects the k-th smallest element quickly by sampling to choose pivots that tightly bracket the target. |
| T0042 | Saddleback search | core | low | Finds a target in a matrix whose rows and columns are sorted by walking from a corner, eliminating a row or column per step. |

#### Array sequence techniques (26)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0043 | Two-pointer technique | core | medium | Solves pair and range problems on sorted arrays in linear time by moving two indexes toward each other or in tandem. |
| T0044 | Sliding window technique | core | medium | Computes properties of all contiguous subarrays of a fixed or variable length by updating a running result as the window shifts. |
| T0045 | Prefix sum array | intro | medium | Precomputes running totals so the sum of any contiguous range can be answered in constant time. |
| T0046 | Difference array | core | medium | Applies many range increment updates in constant time each, then recovers final values with one cumulative pass. |
| T0047 | Kadane's algorithm | core | medium | Finds the maximum sum of a contiguous subarray in linear time. |
| T0048 | Boyer-Moore majority vote algorithm | core | medium | Finds the element occurring more than half the time, if one exists, in one pass with constant memory. |
| T0049 | Floyd's cycle detection | core | medium | Detects a cycle in a sequence or linked list using two pointers at different speeds and finds where the cycle starts. |
| T0050 | Brent's cycle detection | advanced | medium | Finds the cycle length and start of an iterated function using power-of-two resets, with fewer evaluations than Floyd's method. |
| T0051 | Next lexicographic permutation algorithm | core | medium | Transforms a sequence into the next permutation in lexicographic order in place. |
| T0052 | Heap's algorithm | core | low | Generates all permutations of n items so that each differs from the previous by a single swap. |
| T0053 | Steinhaus-Johnson-Trotter algorithm | advanced | low | Generates all permutations so that consecutive ones differ by swapping one adjacent pair. |
| T0054 | Gray code | core | medium | Orders all n-bit numbers so consecutive ones differ in exactly one bit, generated by n XOR (n >> 1). |
| T0055 | Bitmask subset enumeration | core | low | Enumerates all subsets of n items by treating each integer from 0 to 2^n - 1 as a membership mask. |
| T0056 | Monotonic stack | core | medium | Finds for each element the next greater or smaller element in linear time using a stack kept in monotone order. |
| T0057 | Monotonic deque | advanced | medium | Computes the maximum of every fixed-size sliding window in linear time with a deque of decreasing values. |
| T0058 | Merge overlapping intervals | core | low | Combines a collection of intervals into the minimal set of disjoint intervals covering the same points. |
| T0059 | Meet in the middle | advanced | medium | Speeds up exponential searches such as subset sum by splitting the input in halves, enumerating each half, and combining results. |
| T0060 | Coordinate compression | core | low | Maps large or sparse values to small consecutive integers that preserve their relative order. |
| T0061 | Reversal algorithm for array rotation | core | low | Rotates an array by k positions in place using three reversals. |
| T0062 | Juggling algorithm | advanced | low | Rotates an array in place by moving elements along gcd(n, k) independent cycles. |
| T0063 | Josephus problem | core | high | Finds which position survives when every k-th person in a circle is eliminated until one remains. |
| T0064 | Mo's algorithm | advanced | medium | Answers many offline range queries efficiently by sorting them in square-root blocks and moving two endpoints incrementally. |
| T0065 | Inversion counting via merge sort | core | medium | Counts pairs i<j with a[i]>a[j] in O(n log n) by adding counts during the merge step of merge sort. |
| T0066 | De Bruijn sequence | advanced | high | Builds the shortest cyclic string containing every length-n string over an alphabet exactly once as a substring. |
| T0067 | Lehmer code | advanced | medium | Encodes a permutation as a number by counting smaller elements to the right, giving its rank in lexicographic order. |
| T0068 | Summed-area table | core | medium | Precomputes 2D cumulative sums so the sum over any axis-aligned rectangle takes four lookups. |

#### Graph (54)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0069 | Breadth-first search | core | medium | Explores a graph level by level from a source, giving fewest-edge shortest paths in unweighted graphs. |
| T0070 | Depth-first search | core | low | Explores a graph by following each branch as deep as possible before backtracking, used for reachability and structure. |
| T0071 | Dijkstra's algorithm | core | medium | Computes shortest path distances from one source in a graph with nonnegative edge weights. |
| T0072 | Bellman-Ford algorithm | core | medium | Computes single-source shortest paths with negative edge weights and detects negative cycles. |
| T0073 | Floyd-Warshall algorithm | core | medium | Computes shortest path distances between all pairs of vertices by allowing intermediate vertices one at a time. |
| T0074 | A* search algorithm | core | medium | Finds a shortest path to a goal by expanding nodes in order of path cost plus an admissible heuristic estimate. |
| T0075 | Johnson's algorithm | advanced | medium | Computes all-pairs shortest paths in sparse graphs with negative weights by reweighting with Bellman-Ford, then running Dijkstra. |
| T0076 | 0-1 BFS | advanced | medium | Finds shortest paths in graphs whose edge weights are only 0 or 1 in linear time using a deque. |
| T0077 | Bidirectional BFS | advanced | medium | Finds a shortest path faster by searching from the source and the target at once until the two frontiers meet. |
| T0078 | Iterative deepening depth-first search | core | medium | Finds a shallowest goal using repeated depth-limited searches with increasing limits, using little memory. |
| T0079 | Prim's algorithm | core | medium | Builds a minimum spanning tree by repeatedly adding the cheapest edge connecting the tree to a new vertex. |
| T0080 | Kruskal's algorithm | core | medium | Builds a minimum spanning tree by adding edges in increasing weight order whenever they join two different components. |
| T0081 | Boruvka's algorithm | advanced | medium | Builds a minimum spanning tree in rounds by adding every component's cheapest outgoing edge at once. |
| T0082 | Reverse-delete algorithm | advanced | medium | Builds a minimum spanning tree by deleting edges from heaviest to lightest whenever the graph stays connected. |
| T0083 | Kahn's algorithm | core | medium | Produces a topological ordering of a directed acyclic graph by repeatedly removing vertices with no incoming edges. |
| T0084 | DFS-based topological sort | core | medium | Orders a directed acyclic graph's vertices so every edge points forward by listing vertices in reverse DFS finish order. |
| T0085 | Tarjan's strongly connected components algorithm | advanced | medium | Finds the strongly connected components of a directed graph in one DFS using discovery indexes and low-link values. |
| T0086 | Kosaraju's algorithm | core | medium | Finds strongly connected components with two DFS passes, one on the graph and one on its transpose in reverse finish order. |
| T0087 | Tarjan's bridge-finding algorithm | advanced | high | Finds the bridges of an undirected graph, the edges whose removal disconnects it, using DFS low-link values. |
| T0088 | Articulation point algorithm | advanced | high | Finds vertices whose removal disconnects an undirected graph, using DFS discovery times and low-link values. |
| T0089 | Bipartite graph check | core | medium | Tests whether a graph's vertices can be split into two sets with no edge inside either set. |
| T0090 | Three-color DFS cycle detection | core | medium | Detects whether a directed graph contains a cycle by finding an edge back to a node still on the DFS stack. |
| T0091 | Ford-Fulkerson method | core | medium | Computes maximum flow from source to sink by repeatedly pushing flow along augmenting paths in the residual graph. |
| T0092 | Edmonds-Karp algorithm | core | medium | Computes maximum flow by augmenting along shortest paths found with BFS, running in O(V E^2). |
| T0093 | Dinic's algorithm | advanced | medium | Computes maximum flow by building BFS level graphs and sending blocking flows with DFS. |
| T0094 | Push-relabel algorithm | advanced | medium | Computes maximum flow by pushing excess flow locally between vertices and raising vertex heights when stuck. |
| T0095 | Successive shortest path min-cost flow | advanced | high | Finds a maximum flow of minimum total cost by repeatedly augmenting along cheapest residual paths. |
| T0096 | Kuhn's algorithm | advanced | medium | Finds a maximum bipartite matching by searching for augmenting paths from each left vertex with DFS. |
| T0097 | Hopcroft-Karp algorithm | advanced | medium | Finds a maximum bipartite matching in O(E sqrt V) by augmenting along many shortest vertex-disjoint paths per phase. |
| T0098 | Hungarian algorithm | advanced | high | Solves the assignment problem, finding a minimum-cost perfect matching between workers and jobs in O(n^3). |
| T0099 | Gale-Shapley algorithm | core | high | Finds a stable matching between two equal-size groups with preference lists, so no pair prefers each other over their partners. |
| T0100 | Hierholzer's algorithm | advanced | medium | Finds an Eulerian path or circuit that uses every edge exactly once in linear time. |
| T0101 | Fleury's algorithm | core | medium | Finds an Eulerian path by traversing edges one at a time, avoiding bridges unless no other choice remains. |
| T0102 | Held-Karp algorithm | advanced | high | Solves the traveling salesman problem exactly in O(n^2 2^n) using dynamic programming over subsets. |
| T0103 | Nearest neighbor heuristic | core | medium | Builds an approximate traveling salesman tour by always visiting the closest unvisited city next. |
| T0104 | 2-opt | advanced | medium | Improves a traveling salesman tour by reversing a segment whenever swapping two edges shortens the tour. |
| T0105 | Welsh-Powell algorithm | core | medium | Colors a graph greedily by processing vertices in decreasing degree order, giving each the smallest color unused by neighbors. |
| T0106 | DSatur algorithm | advanced | medium | Colors a graph greedily, always next coloring the vertex with the most distinct colors among its neighbors. |
| T0107 | Binary lifting | advanced | high | Answers lowest common ancestor queries in a tree in O(log n) using precomputed 2^k-th ancestor tables. |
| T0108 | Tarjan's offline LCA algorithm | advanced | high | Answers a batch of lowest common ancestor queries in one DFS using union-find to track subtree representatives. |
| T0109 | Bron-Kerbosch algorithm | advanced | high | Lists all maximal cliques of an undirected graph by recursive backtracking over candidate and excluded vertex sets. |
| T0110 | Karger's algorithm | advanced | high | Finds a global minimum cut of a graph with high probability by repeatedly contracting random edges. |
| T0111 | Stoer-Wagner algorithm | advanced | high | Finds a global minimum cut of a weighted undirected graph deterministically by repeated maximum-adjacency orderings and merges. |
| T0112 | Flood fill | intro | low | Finds and recolors the connected region of same-valued cells reachable from a starting cell in a grid. |
| T0113 | Warshall's algorithm | core | medium | Computes the transitive closure of a directed graph, telling which vertices can reach which others. |
| T0114 | Shortest Path Faster Algorithm | advanced | medium | Computes single-source shortest paths with negative edges by relaxing only edges of vertices whose distance just changed. |
| T0115 | 2-SAT algorithm | advanced | high | Decides satisfiability of a boolean formula of two-literal clauses using strongly connected components of the implication graph. |
| T0116 | Greedy best-first search | core | medium | Searches toward a goal by always expanding the node that a heuristic estimates is closest to the goal. |
| T0117 | Iterative deepening A* | advanced | medium | Finds an optimal path with little memory by repeated depth-first searches bounded by increasing cost-plus-heuristic thresholds. |
| T0118 | Critical path method | core | high | Finds the longest chain of dependent tasks in a project schedule, which sets the minimum project duration. |
| T0119 | Havel-Hakimi algorithm | advanced | high | Decides whether a list of integers is the degree sequence of some simple graph. |
| T0120 | Prüfer sequence | advanced | high | Encodes a labeled tree on n vertices as a unique sequence of n-2 labels, giving a bijective proof of Cayley's formula. |
| T0121 | Tree diameter by double BFS | core | medium | Finds the longest path in a tree by searching from any node to the farthest node, then searching again from there. |
| T0122 | Kirchhoff's matrix tree theorem | advanced | high | Counts the spanning trees of a graph as any cofactor of its Laplacian matrix. |

#### Dynamic programming (29)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0123 | 0/1 knapsack | core | medium | Chooses a subset of items, each used at most once, maximizing total value without exceeding a weight capacity. |
| T0124 | Unbounded knapsack | core | medium | Maximizes total value within a weight capacity when each item type may be used any number of times. |
| T0125 | Coin change (minimum coins) | core | medium | Finds the fewest coins from given denominations that add up to a target amount. |
| T0126 | Coin change (number of ways) | core | medium | Counts the distinct combinations of given coin denominations that sum to a target amount. |
| T0127 | Longest common subsequence | core | medium | Finds the longest sequence of characters appearing in both strings in the same order, not necessarily contiguously. |
| T0128 | Longest common substring | core | medium | Finds the longest contiguous string that appears in both input strings. |
| T0129 | Longest increasing subsequence | core | medium | Finds the length of the longest strictly increasing subsequence, in O(n log n) with tail values and binary search. |
| T0130 | Levenshtein distance | core | medium | Measures the minimum number of single-character insertions, deletions, and substitutions needed to turn one string into another. |
| T0131 | Damerau-Levenshtein distance | advanced | medium | Measures string difference counting insertions, deletions, substitutions, and transpositions of adjacent characters. |
| T0132 | Matrix chain multiplication | core | high | Finds the parenthesization of a chain of matrix products that minimizes scalar multiplications. |
| T0133 | Rod cutting | core | medium | Finds how to cut a rod into integer lengths to maximize total sale price. |
| T0134 | Subset sum | core | medium | Decides whether some subset of given integers adds up exactly to a target. |
| T0135 | Partition problem | core | medium | Decides whether a multiset of integers can be split into two subsets with equal sums. |
| T0136 | Longest palindromic subsequence | core | medium | Finds the length of the longest subsequence of a string that reads the same forward and backward. |
| T0137 | Egg dropping puzzle | core | high | Finds the minimum worst-case number of drops needed to find the highest safe floor with k eggs and n floors. |
| T0138 | Word break | core | medium | Decides whether a string can be split into a sequence of dictionary words. |
| T0139 | Weighted interval scheduling | advanced | medium | Chooses non-overlapping weighted intervals that maximize total weight. |
| T0140 | Lattice path counting | intro | medium | Counts monotone paths that move only right or down from the top-left to the bottom-right corner of a grid. |
| T0141 | Maximal square | core | medium | Finds the largest square submatrix containing only 1s in a binary matrix. |
| T0142 | Optimal binary search tree | advanced | high | Builds a binary search tree minimizing expected search cost given key access probabilities. |
| T0143 | Wildcard pattern matching | core | medium | Decides whether a string matches a pattern where ? matches one character and * matches any sequence. |
| T0144 | Regular expression matching (dot and star) | advanced | medium | Decides whether a string fully matches a simple regular expression with . and * operators. |
| T0145 | Shortest common supersequence | core | medium | Finds the shortest string that contains both input strings as subsequences. |
| T0146 | Palindrome partitioning (minimum cuts) | advanced | medium | Finds the fewest cuts that split a string into pieces that are all palindromes. |
| T0147 | Digit DP | advanced | medium | Counts numbers up to N that satisfy a digit property by DP over digit positions with a tight-bound flag. |
| T0148 | Sum over subsets dynamic programming | advanced | high | Computes, for every bitmask, the sum of values over all its submasks in O(n 2^n). |
| T0149 | Convex hull trick | advanced | high | Speeds up DP transitions of the form min over j of m_j x + b_j by keeping only useful lines on a hull. |
| T0150 | Knuth-Plass line breaking | advanced | high | Breaks text into lines to minimize total squared trailing space, giving more even paragraphs than greedy wrapping. |
| T0151 | Hirschberg's algorithm | advanced | medium | Computes an optimal alignment or longest common subsequence in linear space by divide and conquer on the middle row. |

#### Greedy (12)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0152 | Activity selection | core | medium | Selects the maximum number of non-overlapping intervals by repeatedly choosing the one that finishes earliest. |
| T0153 | Fractional knapsack | core | medium | Maximizes value within a capacity when items can be split, by taking the highest value per weight first. |
| T0154 | Greedy coin change | intro | low | Makes change by repeatedly taking the largest coin not exceeding the remaining amount, optimal for canonical coin systems. |
| T0155 | Job sequencing with deadlines | core | medium | Schedules unit-time jobs before their deadlines to maximize total profit. |
| T0156 | Greedy algorithm for Egyptian fractions | core | high | Expresses a fraction as a sum of distinct unit fractions by repeatedly subtracting the largest unit fraction that fits. |
| T0157 | Interval partitioning | core | medium | Finds the fewest resources so that overlapping intervals never share one, which equals the maximum overlap. |
| T0158 | Moore-Hodgson algorithm | advanced | high | Schedules jobs on one machine to minimize the number of late jobs. |
| T0159 | Earliest due date scheduling | core | medium | Orders jobs by due date to minimize the maximum lateness on a single machine. |
| T0160 | Greedy set cover | advanced | high | Approximates the smallest collection of sets covering a universe by repeatedly picking the set covering the most uncovered elements. |
| T0161 | Maximal matching vertex cover approximation | advanced | high | Finds a vertex cover at most twice the minimum size by taking both endpoints of edges in a maximal matching. |
| T0162 | First-fit decreasing bin packing | core | medium | Packs item sizes into few fixed-capacity bins by placing the largest items first, each into the first bin with room. |
| T0163 | Johnson's rule | advanced | high | Orders jobs on a two-machine flow shop to minimize the time until all jobs finish, called the makespan. |

#### Backtracking search (16)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0164 | N-queens backtracking | core | medium | Places N chess queens on an N by N board so that no two attack each other. |
| T0165 | Sudoku backtracking solver | core | low | Solves a Sudoku puzzle by trying digits in empty cells and backtracking when a row, column, or box conflicts. |
| T0166 | Permutation generation by backtracking | intro | low | Generates all orderings of items by choosing an unused item for each position and undoing the choice. |
| T0167 | Combination generation by backtracking | intro | low | Generates all k-element subsets of n items in lexicographic order by recursive choice. |
| T0168 | Warnsdorff's rule | core | high | Finds a knight's tour visiting every chessboard square once by always moving to the square with the fewest onward moves. |
| T0169 | Tower of Hanoi | intro | medium | Moves a stack of disks between pegs one at a time, never placing a larger disk on a smaller one. |
| T0170 | Wall follower | intro | medium | Solves a simply connected maze by keeping one hand on a wall and following it to the exit. |
| T0171 | Trémaux's algorithm | advanced | medium | Solves any maze by marking passages as it walks and never entering a passage already marked twice. |
| T0172 | Knuth's Algorithm X | advanced | high | Finds all exact covers, sets of rows that cover each column exactly once, by recursive backtracking. |
| T0173 | m-coloring backtracking | core | medium | Decides whether a graph's vertices can be colored with m colors so that adjacent vertices differ. |
| T0174 | Word search backtracking | intro | low | Checks whether a word can be spelled by adjacent grid letters without reusing a cell. |
| T0175 | Hamiltonian cycle backtracking | core | high | Finds a cycle that visits every vertex exactly once by extending a path and backtracking at dead ends. |
| T0176 | Rat in a maze | intro | low | Finds a path through a grid maze from the top-left to the bottom-right by trying moves and backtracking. |
| T0177 | Recursive backtracker maze generation | core | high | Generates a perfect maze by randomly carving passages depth-first and backtracking at dead ends. |
| T0178 | Branch and bound | advanced | medium | Solves optimization problems exactly by exploring a decision tree and pruning branches whose optimistic bound cannot beat the best found. |
| T0179 | DPLL algorithm | advanced | high | Decides boolean satisfiability of a CNF formula with backtracking, unit propagation, and pure literal elimination. |

#### String (19)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0180 | Knuth-Morris-Pratt algorithm | core | medium | Finds all occurrences of a pattern in a text in linear time using a precomputed failure function to avoid rechecking. |
| T0181 | Z-algorithm | advanced | medium | Computes for each position the length of the longest substring starting there that matches a prefix of the string, in linear time. |
| T0182 | Rabin-Karp algorithm | core | medium | Finds pattern occurrences by comparing hash values of text windows, updating each window's hash in constant time. |
| T0183 | Boyer-Moore string-search algorithm | advanced | medium | Searches for a pattern by comparing right to left and skipping ahead with bad-character and good-suffix shifts. |
| T0184 | Boyer-Moore-Horspool algorithm | core | medium | A simplified Boyer-Moore search that shifts the pattern using only a bad-character table for the window's last character. |
| T0185 | Manacher's algorithm | advanced | medium | Finds the longest palindromic substring in linear time by reusing mirrored radii inside the current rightmost palindrome. |
| T0186 | Expand around center | core | medium | Finds the longest palindromic substring in O(n^2) time by growing outward from every possible center. |
| T0187 | Aho-Corasick algorithm | advanced | medium | Finds all occurrences of many patterns in a text in one pass using a trie with failure links. |
| T0188 | Suffix array construction (prefix doubling) | advanced | medium | Builds the sorted order of all suffixes of a string in O(n log^2 n) by ranking prefixes of doubling length. |
| T0189 | Kasai's algorithm | advanced | high | Computes the longest common prefix lengths between adjacent sorted suffixes in linear time from a suffix array. |
| T0190 | Suffix automaton | advanced | high | Builds the minimal automaton recognizing all substrings of a string in linear time. |
| T0191 | Soundex | core | high | Encodes a name as a letter plus three digits so that names that sound alike in English get the same code. |
| T0192 | Jaro-Winkler similarity | advanced | high | Measures similarity of two short strings such as names, rewarding matching characters and common prefixes. |
| T0193 | Hamming distance | intro | medium | Counts the positions where two equal-length strings or bit patterns differ, measuring substitution errors. |
| T0194 | Longest common prefix | intro | low | Finds the longest starting substring shared by all strings in a collection. |
| T0195 | Duval's algorithm | advanced | high | Splits a string into a non-increasing sequence of Lyndon words in linear time. |
| T0196 | Booth's algorithm | advanced | high | Finds the lexicographically smallest rotation of a string in linear time. |
| T0197 | Bitap algorithm | advanced | medium | Finds exact or approximate pattern matches using a bitmask state updated by shifts and bitwise operations per text character. |
| T0198 | Ratcliff-Obershelp similarity | advanced | high | Measures string similarity as twice the matched characters over the total length, found via recursive longest common substrings. |

#### Number theory (51)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0199 | Euclidean algorithm | intro | medium | Computes the greatest common divisor of two integers by repeatedly replacing the pair with the smaller number and the remainder. |
| T0200 | Binary GCD algorithm | advanced | medium | Computes the greatest common divisor using only shifts, subtraction, and parity checks. |
| T0201 | Extended Euclidean algorithm | core | high | Finds integers x and y with ax + by = gcd(a, b), used for modular inverses and linear Diophantine equations. |
| T0202 | Least common multiple via GCD | intro | medium | Computes the least common multiple as a times b divided by their greatest common divisor. |
| T0203 | Sieve of Eratosthenes | intro | medium | Lists all primes up to n by crossing out multiples of each prime starting from its square. |
| T0204 | Sieve of Sundaram | advanced | high | Lists odd primes by removing numbers of the form i + j + 2ij and mapping each survivor k to 2k + 1. |
| T0205 | Linear sieve | advanced | medium | Finds all primes up to n and each number's smallest prime factor in linear time, crossing out each composite exactly once. |
| T0206 | Trial division | intro | medium | Factors an integer or tests primality by dividing by candidates up to its square root. |
| T0207 | Fermat primality test | core | high | Probabilistically tests primality by checking whether a^(n-1) is 1 mod n for random bases a. |
| T0208 | Miller-Rabin primality test | advanced | high | Probabilistically tests primality by checking strong-pseudoprime conditions on n-1 = 2^s d for several bases. |
| T0209 | Modular exponentiation | core | medium | Computes a^b mod m in O(log b) multiplications by squaring the base and multiplying on set exponent bits. |
| T0210 | Modular multiplicative inverse | core | high | Finds x with a times x congruent to 1 mod m, via the extended Euclidean algorithm or Fermat's little theorem. |
| T0211 | Chinese remainder theorem | core | high | Finds the unique number modulo the product of pairwise coprime moduli that has given remainders for each modulus. |
| T0212 | Pollard's rho algorithm | advanced | high | Finds a nontrivial factor of a composite number using a pseudorandom sequence and cycle detection on gcd values. |
| T0213 | Pollard's p-1 algorithm | advanced | high | Finds a prime factor p of n when p - 1 has only small prime factors, using modular powers and gcd. |
| T0214 | Euler's totient function | core | high | Counts the integers from 1 to n that are coprime to n, computed from n's distinct prime factors. |
| T0215 | Karatsuba algorithm | advanced | medium | Multiplies large integers with three half-size recursive multiplications instead of four, in about O(n^1.585) time. |
| T0216 | Russian peasant multiplication | intro | medium | Multiplies two integers by halving one, doubling the other, and adding the doubled values where the halved one is odd. |
| T0217 | Fibonacci fast doubling | advanced | medium | Computes the n-th Fibonacci number in O(log n) using identities for F(2k) and F(2k+1). |
| T0218 | Matrix exponentiation for linear recurrences | advanced | high | Computes terms of linear recurrences like Fibonacci in O(log n) by raising a companion matrix to a power by squaring. |
| T0219 | Pascal's triangle | intro | medium | Generates binomial coefficients, where each entry is the sum of the two entries above it. |
| T0220 | Catalan numbers | core | high | Computes the sequence counting balanced parentheses, binary trees, triangulations, and many other recursive structures. |
| T0221 | Collatz sequence | intro | medium | Generates the sequence that halves even numbers and maps odd n to 3n+1, conjectured to always reach 1. |
| T0222 | Digital root | intro | medium | Reduces a number to a single digit by repeatedly summing its digits, which equals 1 + (n-1) mod 9. |
| T0223 | Perfect number | intro | high | Identifies numbers equal to the sum of their proper divisors, such as 6 and 28. |
| T0224 | Amicable numbers | intro | high | Finds pairs of numbers where each equals the sum of the other's proper divisors, like 220 and 284. |
| T0225 | Integer square root | core | medium | Computes the floor of the square root of a nonnegative integer exactly using integer-only iterations. |
| T0226 | Lucas' theorem | advanced | high | Computes binomial coefficients modulo a prime p by multiplying binomials of the base-p digits. |
| T0227 | Sieve of Atkin | advanced | high | Lists primes up to n by toggling numbers with solutions to certain quadratic forms and removing multiples of squares. |
| T0228 | Segmented sieve | advanced | medium | Lists primes in a range [L, R] with limited memory by crossing out multiples of base primes up to sqrt(R) in each block. |
| T0229 | Lucas-Lehmer test | advanced | high | Tests whether a Mersenne number 2^p - 1 is prime using the sequence s = s^2 - 2. |
| T0230 | Solovay-Strassen primality test | advanced | high | Probabilistically tests primality by comparing the Jacobi symbol with Euler's criterion for random bases. |
| T0231 | Fermat's factorization method | core | high | Factors an odd number by finding an a such that a^2 - n is a perfect square. |
| T0232 | Tonelli-Shanks algorithm | advanced | high | Finds a square root of a quadratic residue modulo an odd prime. |
| T0233 | Baby-step giant-step | advanced | high | Solves the discrete logarithm a^x = b mod p in O(sqrt p) time and memory. |
| T0234 | Wilson's theorem | core | high | States that n > 1 is prime exactly when (n-1)! is congruent to -1 mod n, giving a slow primality test. |
| T0235 | Primitive root search | advanced | high | Finds a generator g whose powers produce every nonzero residue modulo a prime. |
| T0236 | Bell numbers | advanced | high | Computes the number of ways to partition a set of n elements, using the Bell triangle. |
| T0237 | Integer partition function | advanced | high | Counts the ways to write n as a sum of positive integers regardless of order. |
| T0238 | Derangement count | core | high | Counts permutations with no element in its original position, via D(n) = (n-1)(D(n-1) + D(n-2)). |
| T0239 | Legendre's formula | core | high | Computes the exponent of a prime p in n! by summing n // p^k, used for counting factorial trailing zeros. |
| T0240 | Continued fraction expansion | core | high | Expresses a rational or real number as a sequence of integer partial quotients, giving best rational approximations. |
| T0241 | Farey sequence | advanced | high | Generates all reduced fractions between 0 and 1 with denominators up to n in increasing order. |
| T0242 | Euclid's formula for Pythagorean triples | core | high | Generates Pythagorean triples with a^2 + b^2 = c^2 from integers m > n as m^2 - n^2, 2mn, m^2 + n^2. |
| T0243 | Hamming numbers | core | high | Generates in order the numbers whose only prime factors are 2, 3, and 5. |
| T0244 | Ackermann function | core | high | Defines a total computable function that grows faster than any primitive recursive function. |
| T0245 | Armstrong numbers | intro | medium | Finds numbers equal to the sum of their own digits each raised to the number of digits. |
| T0246 | Happy numbers | intro | medium | Decides whether repeatedly summing the squares of a number's digits eventually reaches 1. |
| T0247 | Kaprekar's routine | intro | high | Repeatedly subtracts a 4-digit number's ascending-digit arrangement from its descending one, reaching a fixed constant within seven steps. |
| T0248 | Look-and-say sequence | intro | medium | Generates each term by describing runs of digits in the previous term, such as 1, 11, 21, 1211. |
| T0249 | Siamese method | core | high | Builds an odd-order magic square whose rows, columns, and diagonals all have the same sum. |

#### Bit manipulation (12)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0250 | Brian Kernighan's bit counting | core | medium | Counts set bits in an integer with one iteration per set bit by clearing the lowest set bit each time. |
| T0251 | Isolate lowest set bit | core | high | Extracts the value of the least significant 1 bit of an integer using two's complement negation. |
| T0252 | Power of two test | core | medium | Tests whether a positive integer is a power of two by checking that clearing its lowest set bit gives zero. |
| T0253 | XOR swap | intro | medium | Swaps two integer variables without a temporary variable using three XOR assignments. |
| T0254 | XOR to find the unique element | core | high | Finds the one element appearing once when all others appear twice by XORing everything, since x ^ x = 0. |
| T0255 | Bit reversal | core | medium | Reverses the order of the bits in a fixed-width integer, as used in FFT index reordering. |
| T0256 | SWAR popcount | advanced | high | Counts set bits in a 32-bit word in a constant number of steps by summing bit fields in parallel with masks. |
| T0257 | Next power of two by bit smearing | advanced | high | Rounds an integer up to the next power of two by spreading its highest set bit into all lower bits and adding one. |
| T0258 | Gosper's hack | advanced | high | Computes the next larger integer with the same number of set bits, enumerating k-subsets as bitmasks. |
| T0259 | De Bruijn multiplication for trailing zeros | advanced | high | Finds the index of the lowest set bit with one multiplication by a de Bruijn constant and a 32-entry table lookup. |
| T0260 | Parity by XOR folding | core | high | Computes whether an integer has an odd number of set bits by XOR-folding its halves together. |
| T0261 | Submask enumeration | advanced | medium | Enumerates every submask of a bitmask in decreasing order using s = (s - 1) & mask. |

#### Computational geometry (19)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0262 | Shoelace formula | core | high | Computes the area of a simple polygon from its vertex coordinates by summing cross products of consecutive vertices. |
| T0263 | Graham scan | core | medium | Computes the convex hull of points by sorting by angle around the lowest point and discarding right turns. |
| T0264 | Andrew's monotone chain algorithm | core | medium | Computes the convex hull by sorting points by x and building lower and upper chains with a cross-product turn test. |
| T0265 | Jarvis march | core | medium | Computes the convex hull by repeatedly selecting the point making the most counterclockwise turn from the current hull point. |
| T0266 | Quickhull | advanced | medium | Computes the convex hull by recursively finding the farthest point from a dividing line and discarding points inside the triangle. |
| T0267 | Ray casting algorithm | core | high | Decides whether a point is inside a polygon by counting how many polygon edges a horizontal ray from it crosses. |
| T0268 | Winding number algorithm | advanced | high | Decides whether a point is inside a polygon by counting how many times the boundary wraps around it. |
| T0269 | Segment intersection via orientation test | core | high | Decides whether two line segments intersect using signs of cross-product orientations of endpoint triples. |
| T0270 | Closest pair of points (divide and conquer) | advanced | medium | Finds the two closest points among n points in O(n log n) by splitting at the median x and checking a narrow strip. |
| T0271 | Rotating calipers | advanced | high | Finds extreme measures of a convex polygon, such as its diameter or width, by rotating parallel support lines around it. |
| T0272 | Sutherland-Hodgman algorithm | core | high | Clips a polygon against a convex clipping window by clipping successively against each window edge. |
| T0273 | Cohen-Sutherland algorithm | core | high | Clips a line segment to a rectangular window using 4-bit region outcodes to accept or reject quickly. |
| T0274 | Liang-Barsky algorithm | advanced | high | Clips a line segment to a rectangle using the parametric line form and four inequalities on the parameter t. |
| T0275 | Welzl's algorithm | advanced | high | Finds the smallest circle enclosing a set of points in expected linear time by randomized recursion. |
| T0276 | Pick's theorem | core | high | Relates a lattice polygon's area to its interior and boundary lattice points by A = I + B/2 - 1. |
| T0277 | Ear clipping | advanced | high | Triangulates a simple polygon by repeatedly cutting off an ear, a convex vertex whose triangle contains no other vertex. |
| T0278 | Ramer-Douglas-Peucker algorithm | advanced | high | Simplifies a polyline by keeping only points farther than a tolerance from the line between endpoints, recursively. |
| T0279 | Bowyer-Watson algorithm | advanced | high | Builds a Delaunay triangulation by inserting points and retriangulating the cavity of triangles whose circumcircle contains the new point. |
| T0280 | Heron's formula | intro | high | Computes a triangle's area from its three side lengths. |

</details>

<details>
<summary><b>Data structures</b> (87)</summary>

#### Linear (14)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0281 | Stack | intro | low | Store items so the most recently added item is the first one removed. |
| T0282 | Queue | intro | low | Hold items so they are removed in the same order they were added. |
| T0283 | Queue using two stacks | core | medium | Build first-in first-out order from two last-in first-out lists with amortized constant time per operation. |
| T0284 | Circular buffer | core | low | Store a bounded stream of items in fixed memory, reusing slots without shifting elements. |
| T0285 | Deque | intro | low | Allow constant time insertion and removal at both ends of a sequence. |
| T0286 | Dynamic array | intro | medium | Support appending in amortized constant time by growing capacity geometrically when full. |
| T0287 | Singly linked list | intro | low | Store a sequence as chained nodes so insertion and deletion at a known position take constant time. |
| T0288 | Linked list in-place reversal | intro | low | Reverse the order of a chained node sequence using constant extra memory. |
| T0289 | Doubly linked list | intro | low | Allow traversal in both directions and constant time removal of a node given a reference to it. |
| T0290 | Circular linked list | intro | low | Arrange nodes in a cycle so traversal can continue around from any node, as in round-robin rotation. |
| T0291 | Sentinel node | intro | medium | Remove special cases for empty lists and boundaries by keeping a permanent placeholder node. |
| T0292 | XOR linked list | advanced | high | Store a two-way list with a single combined link field per node to save memory. |
| T0293 | Gap buffer | advanced | high | Make text insertions and deletions at the cursor cheap in a text editor. |
| T0294 | Bit array | core | medium | Store many boolean flags compactly using one bit per flag. |

#### Trees (20)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0295 | Binary search tree | intro | low | Keep keys ordered so search, insertion and deletion take time proportional to tree height. |
| T0296 | AVL tree | core | medium | Keep a search tree balanced so operations stay logarithmic in the worst case. |
| T0297 | Red-black tree | core | medium | Keep a search tree approximately balanced using node colors so operations are logarithmic. |
| T0298 | Left-leaning red-black tree | advanced | medium | Provide a simpler balanced search tree that mirrors a 2-3 tree with fewer cases. |
| T0299 | Splay tree | advanced | medium | Move recently accessed keys to the root so frequent accesses are fast with amortized logarithmic cost. |
| T0300 | Treap | advanced | medium | Keep a search tree balanced in expectation by giving each node a random priority. |
| T0301 | Scapegoat tree | advanced | high | Keep a search tree balanced without per-node balance data by occasionally rebuilding unbalanced subtrees. |
| T0302 | Cartesian tree | advanced | medium | Build a tree that is heap-ordered by value and in-order by position, used for range minimum queries. |
| T0303 | Order statistic tree | advanced | medium | Find the k-th smallest key or the rank of a key in logarithmic time. |
| T0304 | B-tree | core | medium | Keep sorted keys in wide nodes so lookups touch few disk blocks. |
| T0305 | Trie | intro | medium | Store strings so that lookups and prefix searches cost time proportional to the key length. |
| T0306 | Radix tree | advanced | medium | Store strings in a space-efficient prefix tree by merging chains of single-child nodes. |
| T0307 | Ternary search tree | advanced | medium | Store strings with three-way branching per character to save memory compared with a full prefix tree. |
| T0308 | Segment tree | core | medium | Answer range sum or range minimum queries and point updates in logarithmic time. |
| T0309 | Segment tree with lazy propagation | advanced | high | Apply updates to whole ranges and answer range queries in logarithmic time by deferring work. |
| T0310 | Fenwick tree | core | high | Maintain prefix sums with point updates in logarithmic time using a compact array. |
| T0311 | Interval tree | advanced | medium | Find all stored intervals that overlap a query point or interval efficiently. |
| T0312 | Rope | advanced | high | Represent very long strings so concatenation, splitting and insertion are fast. |
| T0313 | Van Emde Boas tree | advanced | high | Support successor and predecessor queries on integer keys in O(log log U) time. |
| T0314 | 2-3 tree | core | medium | Keep a search tree perfectly height balanced by allowing nodes with one or two keys. |

#### Heaps (10)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0315 | Binary heap | core | medium | Repeatedly retrieve the smallest or largest item quickly while items are inserted. |
| T0316 | Bottom-up heap construction | core | medium | Turn an unordered array into a heap in linear time. |
| T0317 | d-ary heap | advanced | medium | Generalize a binary heap to d children per node to speed up insertions and key decreases. |
| T0318 | Binomial heap | advanced | high | Provide a priority queue that merges two queues in logarithmic time. |
| T0319 | Pairing heap | advanced | medium | Provide a simple priority queue with fast insert, merge and good practical decrease-key performance. |
| T0320 | Leftist heap | advanced | medium | Provide a priority queue whose merge operation runs in logarithmic time. |
| T0321 | Skew heap | advanced | medium | Provide a mergeable priority queue with amortized logarithmic merge and no balance data. |
| T0322 | Fibonacci heap | advanced | high | Provide a priority queue with amortized constant time insert and decrease-key. |
| T0323 | Min-max heap | advanced | high | Allow both the minimum and the maximum to be retrieved and removed in logarithmic time. |
| T0324 | Indexed priority queue | advanced | medium | Support changing the priority of an item already in the queue efficiently. |

#### Hashing (12)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0325 | Hash table with separate chaining | core | low | Store key-value pairs with expected constant time lookup by handling collisions with per-bucket lists. |
| T0326 | Linear probing | core | medium | Resolve hash collisions in a single array by moving to the next free slot. |
| T0327 | Quadratic probing | core | medium | Resolve hash collisions in an array while reducing clustering of occupied slots. |
| T0328 | Double hashing | core | medium | Resolve hash collisions in an array using a second hash function to choose the step size. |
| T0329 | Hash table resizing | core | medium | Keep lookups fast by growing the table when it gets too full. |
| T0330 | Tombstone deletion | core | high | Delete keys from an open addressing table without breaking later searches. |
| T0331 | Cuckoo hashing | advanced | high | Guarantee worst-case constant time lookups by giving each key two possible slots. |
| T0332 | Robin Hood hashing | advanced | high | Reduce variance in probe lengths for open addressing by favoring keys that are far from home. |
| T0333 | Hopscotch hashing | advanced | high | Keep each key within a small fixed neighborhood of its home slot for cache-friendly lookups. |
| T0334 | Extendible hashing | advanced | high | Grow a disk-based hash index gradually by splitting one bucket at a time through a directory. |
| T0335 | Linear hashing | advanced | high | Grow a hash table one bucket at a time without a directory or full rehash. |
| T0336 | Perfect hashing | advanced | high | Achieve worst-case constant lookup for a fixed set of keys with no collisions. |

#### Probabilistic (10)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0337 | Skip list | advanced | medium | Provide an ordered set with expected logarithmic search using random multi-level shortcuts. |
| T0338 | Bloom filter | core | high | Test set membership in little memory, allowing false positives but never false negatives. |
| T0339 | Counting Bloom filter | advanced | high | Support approximate set membership with deletions by using counters instead of bits. |
| T0340 | Cuckoo filter | advanced | high | Test approximate set membership with deletions using short fingerprints in two candidate buckets. |
| T0341 | Count-min sketch | advanced | high | Estimate item frequencies in a data stream with small memory and one-sided overestimates. |
| T0342 | Count sketch | advanced | high | Estimate item frequencies in a stream with unbiased estimates using random signs. |
| T0343 | HyperLogLog | advanced | high | Estimate the number of distinct items in a huge stream using a few kilobytes of memory. |
| T0344 | Flajolet-Martin algorithm | advanced | high | Estimate the number of distinct elements in a stream from the bit patterns of hashes. |
| T0345 | Misra-Gries summary | advanced | high | Find all items that occur more than n/k times in a stream with k-1 counters. |
| T0346 | Space-saving algorithm | advanced | high | Track the top-k most frequent items in a stream with a fixed number of counters. |

#### Spatial (10)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0347 | Quadtree | core | medium | Index two-dimensional points or regions so range and nearby-point queries skip empty areas. |
| T0348 | Octree | advanced | medium | Index three-dimensional points or volumes by recursively dividing space into eight cubes. |
| T0349 | k-d tree | core | medium | Organize points in k dimensions to answer nearest-neighbor and range queries quickly. |
| T0350 | R-tree | advanced | medium | Index rectangles or geographic objects so that overlap and window queries are fast. |
| T0351 | Binary space partitioning | advanced | high | Recursively divide space by planes to order objects for rendering or collision tests. |
| T0352 | Bounding volume hierarchy | advanced | high | Speed up ray and collision tests by grouping objects inside nested bounding boxes. |
| T0353 | Spatial hash grid | core | medium | Find nearby objects quickly by bucketing positions into fixed-size grid cells. |
| T0354 | Z-order curve | advanced | high | Map multi-dimensional coordinates to one number that preserves spatial locality for indexing. |
| T0355 | Hilbert curve index | advanced | high | Map 2D positions to a 1D order that keeps nearby points close, better than bit interleaving. |
| T0356 | Geohash | core | high | Encode a latitude and longitude as a short string where shared prefixes mean nearby locations. |

#### Other (11)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0357 | Union-find | core | medium | Track which elements belong to the same group under merges in nearly constant time per operation. |
| T0358 | LRU cache | core | medium | Keep a bounded cache that evicts the entry unused for the longest time, with constant time operations. |
| T0359 | LFU cache | advanced | medium | Keep a bounded cache that evicts the entry with the fewest accesses, breaking ties by age. |
| T0360 | Sparse table | advanced | high | Answer range minimum queries on a static array in constant time after preprocessing. |
| T0361 | Square root decomposition | core | medium | Answer range queries and updates in about square root of n time by grouping elements into blocks. |
| T0362 | Compressed sparse row | core | medium | Store a mostly zero matrix compactly while allowing fast row access and matrix-vector products. |
| T0363 | Adjacency list | intro | low | Represent a graph by storing, for each vertex, the list of its neighbors. |
| T0364 | Persistent list | advanced | high | Keep every old version of a structure available after updates by sharing unchanged parts. |
| T0365 | Zipper | advanced | high | Navigate and edit an immutable structure at a focus point efficiently. |
| T0366 | Hash array mapped trie | advanced | high | Provide a persistent map with fast lookups and updates by branching on chunks of the key's hash. |
| T0367 | Piece table | advanced | high | Represent an edited text document as references into an original buffer and an append-only buffer. |

</details>

<details>
<summary><b>Software engineering</b> (115)</summary>

#### Design patterns (39)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0368 | Singleton pattern | core | medium | Ensure a class has only one instance and provide a global access point to it. |
| T0369 | Borg pattern | advanced | high | Let many instances share one state so they behave like a single object. |
| T0370 | Factory method pattern | core | medium | Let subclasses decide which concrete class to instantiate through an overridable creation method. |
| T0371 | Abstract factory pattern | core | medium | Create families of related objects without naming their concrete classes. |
| T0372 | Builder pattern | core | medium | Construct a complex object step by step, separating construction from its final representation. |
| T0373 | Prototype pattern | core | medium | Create new objects by copying a configured existing object instead of constructing from scratch. |
| T0374 | Adapter pattern | core | medium | Make a class with an incompatible interface usable where a different interface is expected. |
| T0375 | Bridge pattern | advanced | high | Separate an abstraction from its implementation so both can vary independently. |
| T0376 | Composite pattern | core | medium | Treat individual objects and groups of objects uniformly through a shared interface. |
| T0377 | Decorator pattern | core | medium | Add responsibilities to an object dynamically by wrapping it in objects with the same interface. |
| T0378 | Facade pattern | core | medium | Provide one simple interface to a complex subsystem of many classes. |
| T0379 | Flyweight pattern | advanced | high | Save memory by sharing objects that hold common intrinsic state among many users. |
| T0380 | Proxy pattern | core | medium | Control access to another object through a stand-in, for lazy loading, caching or protection. |
| T0381 | Chain of responsibility pattern | core | medium | Pass a request along a series of handlers until one of them handles it. |
| T0382 | Command pattern | core | medium | Wrap a request as an object so it can be queued, logged or undone. |
| T0383 | Interpreter pattern | advanced | medium | Represent a simple language's grammar as classes and evaluate sentences by walking those objects. |
| T0384 | Iterator pattern | core | low | Access the elements of a collection sequentially without exposing its internal representation. |
| T0385 | Mediator pattern | advanced | high | Reduce direct coupling between objects by routing their communication through a central object. |
| T0386 | Memento pattern | core | medium | Capture and restore an object's internal state without exposing its details, typically for undo. |
| T0387 | Observer pattern | core | medium | Notify all dependent objects automatically when one object's state changes. |
| T0388 | State pattern | core | medium | Let an object change its behavior when its internal state changes by delegating to state objects. |
| T0389 | Strategy pattern | core | medium | Make a family of interchangeable algorithms selectable at runtime behind one interface. |
| T0390 | Template method pattern | core | medium | Define an algorithm's skeleton in a base class and let subclasses fill in specific steps. |
| T0391 | Visitor pattern | advanced | high | Add new operations over a set of object classes without modifying those classes. |
| T0392 | Double dispatch | advanced | high | Choose behavior based on the runtime types of two objects rather than one. |
| T0393 | Null object pattern | core | medium | Avoid None checks by supplying an object that does nothing in place of a missing one. |
| T0394 | Dependency injection | core | medium | Supply an object's collaborators from outside so they can be swapped, for example in tests. |
| T0395 | Service locator | advanced | medium | Let code fetch its dependencies by name from a central registry. |
| T0396 | Publish-subscribe | core | medium | Decouple senders from receivers by routing messages through named topics. |
| T0397 | Middleware pipeline | core | medium | Process requests through a chain of layered handlers that can each modify or stop the flow. |
| T0398 | Repository pattern | core | medium | Hide data storage details behind a collection-like interface for domain objects. |
| T0399 | Unit of work | advanced | medium | Track changes to objects during a business operation and commit them together. |
| T0400 | Model-view-controller | core | medium | Separate data, presentation and input handling so each can change independently. |
| T0401 | Table-driven finite state machine | core | low | Model behavior as states and transitions looked up from a table rather than nested conditionals. |
| T0402 | Entity component system | advanced | high | Compose game objects from data components processed by separate systems instead of class hierarchies. |
| T0403 | Fluent interface | intro | low | Make object configuration read like a sentence by having methods return the object itself. |
| T0404 | Specification pattern | advanced | medium | Encode business rules as combinable predicate objects. |
| T0405 | Command query responsibility segregation | advanced | high | Use separate models for updating data and for reading it. |
| T0406 | Plugin registry | core | medium | Let new implementations add themselves to a lookup table so code can find them by name. |

#### Reliability performance (31)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0407 | Memoization | intro | low | Avoid repeated work by caching a function's results for inputs it has already seen. |
| T0408 | Time-to-live cache | core | medium | Cache values but treat each entry as stale after a fixed time so data stays fresh. |
| T0409 | Lazy initialization | intro | low | Delay creating an expensive object until it is first needed. |
| T0410 | Debouncing | core | high | Run an action only after a burst of rapid events has stopped, to avoid redundant work. |
| T0411 | Throttling | core | medium | Limit how often an action can run, ignoring calls that come too soon after the last run. |
| T0412 | Exponential backoff with jitter | core | high | Retry failed operations with growing random delays to avoid overloading a recovering service. |
| T0413 | Circuit breaker | core | high | Stop calling a failing dependency for a while so failures do not cascade, then test recovery. |
| T0414 | Token bucket | core | high | Limit request rate while allowing short bursts up to a fixed capacity. |
| T0415 | Leaky bucket | core | high | Smooth bursty traffic into a steady outflow rate, dropping excess when the buffer is full. |
| T0416 | Fixed window counter | core | medium | Limit requests per client to a maximum number per fixed time interval. |
| T0417 | Sliding window log | core | medium | Limit requests precisely over any rolling time interval by remembering recent request times. |
| T0418 | Sliding window counter | advanced | high | Approximate a rolling-window request limit cheaply by weighting the previous fixed window's count. |
| T0419 | Idempotency key | core | high | Make retried requests safe by ensuring repeated submissions with the same key apply only once. |
| T0420 | Optimistic concurrency control | core | high | Detect conflicting concurrent updates without locks by checking a version number at write time. |
| T0421 | Object pool | core | medium | Reuse expensive objects such as connections instead of creating and destroying them repeatedly. |
| T0422 | Copy-on-write | core | high | Share data between copies until one of them modifies it, avoiding unnecessary copying. |
| T0423 | Double buffering | core | high | Prevent readers from seeing a half-updated state by writing into a back buffer and then swapping. |
| T0424 | Dirty flag | core | medium | Avoid recomputing derived data until its inputs have actually changed. |
| T0425 | Event sourcing | advanced | high | Store every change as an immutable event and rebuild current state by replaying them. |
| T0426 | Write-through cache | core | medium | Keep cache and backing store consistent by writing to both on every update. |
| T0427 | Write-behind cache | core | medium | Speed up writes by updating the cache immediately and flushing to the backing store later in batches. |
| T0428 | Cache-aside | core | medium | Load data into a cache only when it is requested and missing, with the application managing the cache. |
| T0429 | Cursor-based pagination | core | high | Page through large ordered results stably and efficiently by resuming after the last seen key. |
| T0430 | Bulkhead pattern | advanced | high | Isolate resources per dependency so a failure or overload in one part cannot exhaust everything. |
| T0431 | Backpressure | advanced | high | Slow down producers when consumers fall behind, so queues do not grow without bound. |
| T0432 | Load shedding | advanced | high | Keep a system responsive under overload by rejecting some low-priority requests early. |
| T0433 | Request coalescing | advanced | high | Let many identical concurrent requests share one in-flight computation instead of duplicating it. |
| T0434 | Hedged requests | advanced | high | Reduce tail latency by sending a duplicate request if the first is slow and using whichever answers first. |
| T0435 | Probabilistic early expiration | advanced | high | Prevent many clients from recomputing an expired cache entry at once by refreshing randomly early. |
| T0436 | Dead letter queue | core | medium | Set aside messages that keep failing so they do not block processing and can be inspected later. |
| T0437 | Percentage feature rollout | core | high | Turn a feature on for a stable fraction of users by hashing their ids. |

#### Concurrency (30)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0438 | Mutex | core | medium | Ensure only one thread at a time runs a critical section to prevent data races. |
| T0439 | Semaphore | core | medium | Limit how many threads can use a resource at the same time using a counter. |
| T0440 | Readers-writers lock | core | medium | Let many readers access shared data at once while giving writers exclusive access. |
| T0441 | Producer-consumer with bounded buffer | core | low | Coordinate threads that create work and threads that process it through a fixed-size shared queue. |
| T0442 | Dining philosophers | core | high | Avoid deadlock among processes sharing resources in a cycle by acquiring locks in a global order. |
| T0443 | Double-checked locking | advanced | high | Lazily create a shared object safely in threaded code while avoiding lock cost after creation. |
| T0444 | Compare-and-swap loop | advanced | high | Update shared data without locks by retrying until no other thread changed it in between. |
| T0445 | Spinlock | core | medium | Protect a short critical section by having waiting threads loop actively until the lock is free. |
| T0446 | Ticket lock | advanced | high | Provide a fair spinning lock that serves waiting threads in arrival order. |
| T0447 | Barrier | core | medium | Make a group of threads wait until all of them reach the same point before any continues. |
| T0448 | Countdown latch | core | medium | Let threads wait until a set number of events have happened elsewhere. |
| T0449 | Condition variable | core | medium | Let threads sleep until another thread signals that a shared condition may have become true. |
| T0450 | Thread pool | core | low | Reuse a fixed set of worker threads to run many tasks, avoiding per-task thread creation. |
| T0451 | Futures and promises | core | medium | Represent a result that will be available later so code can start work now and wait for it when needed. |
| T0452 | Peterson's algorithm | advanced | high | Achieve mutual exclusion between two threads using only shared memory reads and writes. |
| T0453 | Dekker's algorithm | advanced | high | Achieve mutual exclusion between two threads with shared variables, the first known correct solution. |
| T0454 | Lamport's bakery algorithm | advanced | high | Provide mutual exclusion for many threads by having each take a numbered ticket. |
| T0455 | Banker's algorithm | core | high | Avoid deadlock by granting resource requests only if the system stays in a safe state. |
| T0456 | Wait-for graph deadlock detection | core | medium | Detect deadlock by finding a cycle among processes waiting on each other. |
| T0457 | Actor model | advanced | medium | Structure concurrent programs as independent units that interact only by sending messages. |
| T0458 | Work stealing | advanced | high | Balance load across workers by letting idle workers take tasks from busy workers' queues. |
| T0459 | Treiber stack | advanced | high | Provide a concurrent last-in first-out structure without locks. |
| T0460 | Sleeping barber problem | core | high | Coordinate a server and arriving clients with limited waiting space without races or deadlock. |
| T0461 | Event loop | core | medium | Handle many tasks concurrently on one thread by dispatching ready events to callbacks. |
| T0462 | Cooperative multitasking | core | medium | Run several tasks on one thread by having each voluntarily yield control. |
| T0463 | Fork-join | core | low | Split a task into subtasks that run in parallel and then combine their results. |
| T0464 | Read-copy-update | advanced | high | Let readers proceed without locks while writers publish new versions and reclaim old ones after readers finish. |
| T0465 | Seqlock | advanced | high | Let readers read shared data without blocking writers, retrying if a write happened during the read. |
| T0466 | Software transactional memory | advanced | high | Run blocks of memory operations atomically by logging reads and writes and retrying on conflict. |
| T0467 | Channels (CSP) | advanced | medium | Coordinate concurrent processes by passing values over channels instead of sharing memory. |

#### Developer tools (15)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0468 | Myers diff algorithm | advanced | high | Find a shortest edit script turning one text into another for diff tools. |
| T0469 | Line-based diff | core | low | Show how two files differ as lines kept, removed and added, built from their common subsequence. |
| T0470 | Patience diff | advanced | high | Produce more readable diffs by anchoring on lines that appear exactly once in both files. |
| T0471 | Three-way merge | core | high | Combine two edited versions of a file using their common ancestor and flag conflicting edits. |
| T0472 | Content-addressable storage | core | high | Store data under the hash of its contents so identical content is stored once and is tamper evident. |
| T0473 | Semantic version comparison | intro | medium | Order software version strings correctly, including pre-release tags. |
| T0474 | Bisection debugging | core | medium | Find the first commit that introduced a bug by testing midpoints between a good and a bad version. |
| T0475 | Make-style incremental rebuild | core | high | Rebuild only targets whose inputs changed since the last build, using file modification times. |
| T0476 | rsync algorithm | advanced | high | Send only the changed parts of a file over a network by matching blocks the receiver already has. |
| T0477 | Delta debugging | advanced | high | Automatically shrink a failing input to a small one that still triggers the bug. |
| T0478 | Property-based testing | core | medium | Test code against many random inputs checking general properties, shrinking any counterexample found. |
| T0479 | Fuzzing | core | medium | Find crashes and bugs by feeding programs large numbers of random or mutated inputs. |
| T0480 | Mutation testing | advanced | high | Measure test suite quality by checking whether tests fail when the code is deliberately altered. |
| T0481 | Statement coverage measurement | core | medium | Measure which lines of code a test run actually executes. |
| T0482 | Cyclomatic complexity | core | high | Measure how many independent paths run through a function as a sign of testing effort and complexity. |

</details>

<details>
<summary><b>Systems</b> (136)</summary>

#### Operating systems (34)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0483 | First-come, first-served scheduling | intro | low | Schedule processes in arrival order, which is simple but can make short jobs wait behind long ones. |
| T0484 | Shortest job first scheduling | core | medium | Minimize average waiting time by running the shortest available job next. |
| T0485 | Shortest remaining time first | core | medium | Preemptively run the job with the least remaining work to minimize average waiting time. |
| T0486 | Round-robin scheduling | intro | low | Share the CPU fairly by giving each ready process a fixed time quantum in turn. |
| T0487 | Priority scheduling with aging | core | high | Run high-priority processes first while gradually raising waiting processes' priority to prevent starvation. |
| T0488 | Highest response ratio next | advanced | high | Favor short jobs while preventing starvation by ranking jobs by waiting time relative to service time. |
| T0489 | Multilevel feedback queue | core | high | Approximate shortest-job-first without knowing job lengths by demoting jobs that use their full time slice. |
| T0490 | Lottery scheduling | advanced | medium | Share CPU time in proportion to ticket counts using random draws. |
| T0491 | Stride scheduling | advanced | high | Share CPU time deterministically in proportion to tickets by advancing each job's pass value. |
| T0492 | Completely Fair Scheduler | advanced | high | Give each task a fair share of CPU by always running the task with the least weighted virtual runtime. |
| T0493 | Earliest deadline first | advanced | medium | Schedule real-time tasks by always running the one with the nearest deadline. |
| T0494 | Rate-monotonic scheduling | advanced | high | Assign fixed real-time priorities by task period so shorter-period tasks preempt longer ones. |
| T0495 | FIFO page replacement | intro | medium | Choose which memory page to evict on a page fault by removing the oldest loaded page. |
| T0496 | LRU page replacement | core | medium | Evict the memory page that has not been used for the longest time on a page fault. |
| T0497 | Clock page replacement | core | high | Approximate least-recently-used page eviction cheaply using a reference bit and a circular hand. |
| T0498 | Optimal page replacement | core | medium | Evict the page whose next use is farthest in the future, giving the fewest possible faults as a benchmark. |
| T0499 | Belady's anomaly | core | high | Show that giving FIFO page replacement more memory frames can increase the number of page faults. |
| T0500 | Working set model | advanced | high | Estimate the pages a process actively needs within a recent window to prevent thrashing. |
| T0501 | Multi-level page table translation | core | high | Translate virtual addresses to physical addresses using nested tables to save memory. |
| T0502 | Translation lookaside buffer | core | high | Speed up address translation by caching recent page-to-frame mappings. |
| T0503 | Buddy memory allocation | core | high | Allocate memory in power-of-two blocks that can be split and merged quickly to limit fragmentation. |
| T0504 | First-fit allocation | intro | medium | Allocate memory by taking the first free hole large enough for the request. |
| T0505 | Best-fit allocation | intro | medium | Allocate memory from the smallest free hole that still fits the request to reduce wasted space. |
| T0506 | Worst-fit allocation | intro | medium | Allocate memory from the largest free hole so the leftover piece stays usable. |
| T0507 | Next-fit allocation | core | medium | Allocate memory with a first-fit search that resumes where the previous search stopped. |
| T0508 | Slab allocation | advanced | high | Speed up kernel allocation of same-sized objects by keeping caches of preformatted object slots. |
| T0509 | Free list allocator | core | medium | Manage heap memory by tracking free blocks in a list and merging neighbors when freed. |
| T0510 | SSTF disk scheduling | core | medium | Reduce disk head movement by always serving the pending request closest to the current head. |
| T0511 | SCAN disk scheduling | core | medium | Serve disk requests by sweeping the head in one direction, then reversing, like an elevator. |
| T0512 | C-SCAN disk scheduling | core | medium | Give more uniform disk wait times by sweeping in one direction only and jumping back to the start. |
| T0513 | LOOK disk scheduling | core | medium | Sweep the disk head only as far as the last pending request in each direction before reversing. |
| T0514 | Inode block addressing | core | high | Map a file's byte offsets to disk blocks with direct and multi-level indirect pointers. |
| T0515 | File allocation table | core | high | Locate a file's disk clusters by following a chain of entries in a table. |
| T0516 | Priority inheritance protocol | advanced | high | Prevent priority inversion by temporarily raising a lock holder's priority to that of the highest waiter. |

#### Distributed systems (43)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0517 | Consistent hashing | core | high | Assign keys to servers so that adding or removing a server moves only a small fraction of keys. |
| T0518 | Rendezvous hashing | advanced | high | Assign each key to a server consistently so that removing a server only moves its own keys. |
| T0519 | Jump consistent hash | advanced | high | Map keys to a numbered set of buckets with minimal movement when buckets are added, using no memory. |
| T0520 | Lamport timestamps | core | high | Order events across processes consistently with causality without synchronized physical clocks. |
| T0521 | Vector clocks | core | high | Detect whether two events in a distributed system are causally related or concurrent. |
| T0522 | Hybrid logical clock | advanced | high | Produce timestamps close to physical time that still respect causal order. |
| T0523 | Two-phase commit | core | high | Make a transaction across several nodes either commit everywhere or abort everywhere. |
| T0524 | Three-phase commit | advanced | high | Make distributed commit non-blocking under coordinator crashes by adding a pre-commit phase. |
| T0525 | Raft leader election | advanced | high | Elect a single leader among replicas in each term so they can agree on a replicated log. |
| T0526 | Raft log replication | advanced | high | Keep followers' logs identical to the leader's and commit entries once a majority stores them. |
| T0527 | Paxos | advanced | high | Let unreliable processes agree on a single value even when some fail. |
| T0528 | Byzantine generals oral messages | advanced | high | Reach agreement despite some participants sending conflicting or malicious messages. |
| T0529 | Gossip protocol | core | medium | Spread information through a large cluster by having each node repeatedly share it with random peers. |
| T0530 | Bully algorithm | core | high | Elect a coordinator in a distributed system by choosing the highest-numbered live process. |
| T0531 | Chang-Roberts algorithm | advanced | high | Elect a leader on a ring of processes by passing ids around and keeping the largest. |
| T0532 | G-Counter CRDT | advanced | high | Count events across replicas that can update independently and merge without conflicts. |
| T0533 | PN-Counter CRDT | advanced | high | Support both increments and decrements on a replicated counter that merges without conflicts. |
| T0534 | LWW register | advanced | medium | Resolve concurrent writes to a replicated value by keeping the one with the latest timestamp. |
| T0535 | OR-Set CRDT | advanced | high | Provide a replicated set where adds and removes merge correctly, letting a concurrent add survive a remove. |
| T0536 | 2P-Set CRDT | advanced | high | Provide a replicated set supporting removal where removed elements can never be re-added. |
| T0537 | Quorum reads and writes | core | high | Guarantee that reads see the latest write by making read and write replica sets overlap. |
| T0538 | MapReduce | core | medium | Process huge datasets in parallel by mapping records to key-value pairs, grouping by key, and reducing each group. |
| T0539 | Heartbeat failure detector | core | medium | Decide that a remote node has crashed if it has not sent a periodic signal within a timeout. |
| T0540 | Phi accrual failure detector | advanced | high | Express suspicion that a node failed as a continuous level based on heartbeat arrival statistics. |
| T0541 | Chandy-Lamport snapshot | advanced | high | Record a consistent global state of a distributed system without stopping it. |
| T0542 | Dijkstra-Scholten termination detection | advanced | high | Detect when a distributed computation has finished by tracking a tree of outstanding work. |
| T0543 | Leader lease | advanced | high | Let a leader serve reads safely for a bounded time without contacting a quorum each time. |
| T0544 | Fencing tokens | advanced | high | Prevent a stale lock holder from corrupting data by attaching an increasing number to each lock grant. |
| T0545 | Snowflake ID generation | core | high | Generate unique, roughly time-ordered 64-bit ids on many machines without coordination. |
| T0546 | Hinted handoff | advanced | high | Keep accepting writes when a replica is down by storing them temporarily on another node and delivering later. |
| T0547 | Read repair | advanced | high | Fix stale replicas opportunistically during reads by writing back the newest value. |
| T0548 | Anti-entropy with Merkle trees | advanced | high | Find and repair differences between replicas efficiently by comparing hash trees of their data ranges. |
| T0549 | Primary-backup replication | core | medium | Keep backup copies in sync with a primary so a backup can take over if the primary fails. |
| T0550 | Chain replication | advanced | high | Provide strongly consistent replication by passing writes down a chain and serving reads from the tail. |
| T0551 | Ricart-Agrawala algorithm | advanced | high | Achieve mutual exclusion among distributed processes using timestamped request and reply messages. |
| T0552 | Token ring mutual exclusion | core | high | Ensure only one process uses a shared resource by passing a single permission token around a ring. |
| T0553 | Cristian's algorithm | core | high | Synchronize a client clock with a time server by adjusting for half the round-trip time. |
| T0554 | Berkeley algorithm | core | high | Synchronize clocks of a group of machines to their average without an external time source. |
| T0555 | Chord distributed hash table | advanced | high | Locate the node responsible for a key in a peer-to-peer ring in a logarithmic number of hops. |
| T0556 | Kademlia | advanced | high | Find nodes and values in a peer-to-peer network using an XOR distance between ids. |
| T0557 | Operational transformation | advanced | high | Let users edit a shared document concurrently by transforming operations against each other so copies converge. |
| T0558 | Saga pattern | advanced | high | Maintain consistency across services without distributed locks by pairing each step with an undo action. |
| T0559 | Transactional outbox | advanced | high | Publish events reliably by saving them in the same database transaction as the data change, then relaying them. |

#### Databases storage (29)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0560 | B+ tree index | core | medium | Index database records so point and range lookups touch few disk pages. |
| T0561 | Nested loop join | core | medium | Combine two tables on a matching condition by comparing every pair of rows. |
| T0562 | Hash join | core | medium | Join two tables efficiently on equality by building a hash table on the smaller one and probing it. |
| T0563 | Grace hash join | advanced | high | Join tables larger than memory by partitioning both on the join key and joining matching partitions. |
| T0564 | Sort-merge join | core | medium | Join two tables by sorting both on the key and scanning them together. |
| T0565 | External merge sort | core | medium | Sort data larger than memory by sorting chunks into runs and merging the runs. |
| T0566 | Hash aggregation | core | low | Compute grouped aggregates by accumulating each group's result in a hash table. |
| T0567 | Volcano iterator model | core | medium | Execute query plans by composing operators that each pull one row at a time from their child. |
| T0568 | Selinger join ordering | advanced | high | Choose the cheapest order to join several tables using cost estimates and dynamic programming over subsets. |
| T0569 | Histogram selectivity estimation | advanced | high | Estimate how many rows a predicate matches so a query optimizer can choose a good plan. |
| T0570 | Write-ahead logging | core | high | Make changes durable and recoverable by logging them before applying them to stored data. |
| T0571 | ARIES recovery | advanced | high | Recover a database after a crash by analyzing the log, redoing history, and undoing uncommitted transactions. |
| T0572 | Shadow paging | advanced | high | Make updates atomic by writing changed pages to new locations and switching a root pointer at commit. |
| T0573 | Log-structured merge tree | advanced | high | Achieve fast writes by buffering in memory and flushing sorted files that are merged in the background. |
| T0574 | Sorted string table | advanced | high | Store immutable sorted key-value files with a sparse index for fast lookups. |
| T0575 | Multiversion concurrency control | advanced | high | Let readers see a consistent snapshot without blocking writers by keeping multiple versions of each row. |
| T0576 | Two-phase locking | core | high | Guarantee serializable transactions by acquiring all locks before releasing any. |
| T0577 | Multiple granularity locking | advanced | high | Lock at table or row level efficiently by placing intention locks on ancestors. |
| T0578 | Timestamp ordering | advanced | high | Ensure serializable transactions by ordering conflicting operations by transaction start timestamps. |
| T0579 | Wait-die and wound-wait | advanced | high | Prevent deadlock in lock-based transactions by deciding by age whether a requester waits or a transaction aborts. |
| T0580 | Conflict serializability test | core | high | Check whether an interleaved transaction schedule is equivalent to some serial order. |
| T0581 | Bitmap index | core | medium | Answer filters on low-cardinality columns quickly by keeping one bit vector per distinct value. |
| T0582 | Zone maps | advanced | high | Skip whole storage blocks during scans by recording each block's minimum and maximum values. |
| T0583 | Buffer pool manager | core | high | Cache disk pages in a fixed set of memory frames, tracking pins and dirty pages for eviction and write-back. |
| T0584 | LRU-K page replacement | advanced | high | Evict buffer pages based on the time of their K-th most recent access to resist one-time scans. |
| T0585 | Slotted page layout | advanced | high | Store variable-length records in a fixed-size page using a slot array that points to record offsets. |
| T0586 | Range-based sharding | core | medium | Split data across servers by contiguous key ranges so range scans hit few servers. |
| T0587 | Hash-based sharding | core | medium | Spread data evenly across servers by hashing each key to a partition. |
| T0588 | Group commit | advanced | high | Increase transaction throughput by flushing the log for many commits in a single disk write. |

#### Networking (30)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0589 | Stop-and-wait ARQ | core | medium | Deliver data reliably over a lossy link by sending one frame and waiting for its acknowledgment. |
| T0590 | Go-Back-N ARQ | core | high | Send several frames before acknowledgment and resend all unacknowledged frames after a loss. |
| T0591 | Selective Repeat ARQ | core | high | Send several frames and retransmit only the specific frames that were lost. |
| T0592 | Sliding window flow control | core | high | Prevent a fast sender from overwhelming a receiver by limiting unacknowledged data to an advertised window. |
| T0593 | TCP three-way handshake | core | medium | Establish a TCP connection by synchronizing initial sequence numbers between client and server. |
| T0594 | TCP state machine | advanced | medium | Model the lifecycle of a TCP connection from open through teardown, including TIME_WAIT. |
| T0595 | AIMD congestion control | core | high | Share network bandwidth fairly by growing the sending rate linearly and halving it on loss. |
| T0596 | TCP slow start | core | high | Probe available network capacity quickly at connection start by doubling the window each round trip. |
| T0597 | TCP fast retransmit and fast recovery | advanced | high | Recover from a single lost segment quickly without waiting for a timeout or restarting from a tiny window. |
| T0598 | TCP CUBIC | advanced | high | Grow the congestion window as a cubic function of time since the last loss for high-bandwidth networks. |
| T0599 | Nagle's algorithm | core | high | Reduce tiny packets on a network by buffering small writes until earlier data is acknowledged. |
| T0600 | Jacobson RTT estimation | advanced | high | Set a retransmission timeout that adapts to measured round-trip time and its variation. |
| T0601 | Karn's algorithm | advanced | high | Avoid wrong round-trip estimates by ignoring samples from retransmitted segments and backing off the timeout. |
| T0602 | Binary exponential backoff | core | high | Resolve repeated collisions on a shared medium by waiting a random number of slots from a doubling range. |
| T0603 | Slotted ALOHA | core | high | Let many stations share a channel by transmitting in time slots and retrying randomly after collisions. |
| T0604 | Longest prefix match | core | high | Choose the most specific routing table entry for a destination IP address. |
| T0605 | CIDR subnet calculation | intro | medium | Compute network address, broadcast address and host range from an IP address and prefix length. |
| T0606 | Distance-vector routing | core | high | Let routers compute routes by repeatedly exchanging cost tables with neighbors. |
| T0607 | Split horizon with poison reverse | advanced | high | Prevent routing loops and slow convergence in distance-vector routing by not advertising routes back to their source. |
| T0608 | Link-state routing | core | high | Let every router learn the full network topology by flooding link advertisements, then compute its own routes. |
| T0609 | Learning switch | core | high | Forward Ethernet frames only to the right port by learning which addresses appear on which ports. |
| T0610 | Spanning Tree Protocol | advanced | high | Prevent loops in a bridged Ethernet network by electing a root and disabling redundant links. |
| T0611 | Network address translation | core | high | Let many private hosts share one public IP address by rewriting addresses and ports in packets. |
| T0612 | IP fragmentation and reassembly | core | medium | Split packets larger than a link's maximum size into fragments and reassemble them at the destination. |
| T0613 | Bit stuffing | core | high | Prevent the frame delimiter pattern from appearing inside data by inserting extra bits. |
| T0614 | Byte stuffing | core | medium | Let a frame delimiter byte appear safely in the payload by escaping it. |
| T0615 | Weighted fair queuing | advanced | high | Share link bandwidth among flows in proportion to weights by ordering packets by virtual finish times. |
| T0616 | Deficit round robin | advanced | high | Schedule variable-size packets fairly across flows in constant time per packet. |
| T0617 | Random early detection | advanced | high | Avoid congestion and global synchronization by dropping packets with rising probability as the queue grows. |
| T0618 | Iterative DNS resolution | core | medium | Find a domain name's IP address by querying root, top-level and authoritative name servers in turn. |

</details>

<details>
<summary><b>Languages and compilers</b> (74)</summary>

#### Parsing (15)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0619 | Maximal munch tokenization | core | medium | Split source text into tokens, always taking the longest possible match at each position. |
| T0620 | Recursive descent parser | core | medium | Parse input according to a grammar with one function per grammar rule. |
| T0621 | Shunting-yard algorithm | core | medium | Convert infix arithmetic expressions to postfix order respecting operator precedence and parentheses. |
| T0622 | Pratt parser | advanced | high | Parse expressions with precedence and associativity using per-token binding powers. |
| T0623 | Precedence climbing | advanced | medium | Parse binary operator expressions with correct precedence and associativity in one recursive function. |
| T0624 | Reverse Polish notation evaluation | intro | medium | Evaluate arithmetic written with operators after their operands, without parentheses. |
| T0625 | LL(1) parsing table | core | high | Parse a grammar deterministically top-down using one lookahead token and a precomputed table. |
| T0626 | FIRST and FOLLOW sets | core | high | Compute which tokens can begin or follow each grammar symbol, needed to build predictive parsers. |
| T0627 | Left recursion elimination | core | high | Rewrite a grammar so top-down parsers do not loop forever on rules that refer to themselves first. |
| T0628 | Shift-reduce parsing | advanced | high | Parse input bottom-up by shifting tokens and reducing handles to nonterminals using a parse table. |
| T0629 | CYK algorithm | advanced | high | Decide whether a string belongs to a context-free grammar in Chomsky normal form using a table. |
| T0630 | Earley parser | advanced | high | Parse any context-free grammar, including ambiguous ones, using sets of partially matched rules. |
| T0631 | Packrat parser | advanced | high | Parse with ordered choice and unlimited backtracking in linear time by memoizing rule results per position. |
| T0632 | Parser combinators | advanced | medium | Build parsers by combining small parser functions with higher-order functions for sequence, choice and repetition. |
| T0633 | Off-side rule tokenization | advanced | high | Turn indentation into explicit block start and end tokens for languages like Python. |

#### Evaluation optimization (22)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0634 | Tree-walking interpreter | core | low | Execute a program by recursively evaluating the nodes of its syntax tree. |
| T0635 | Meta-circular evaluator | advanced | medium | Interpret a language using the same language, defining evaluation through mutually recursive eval and apply. |
| T0636 | Bytecode stack virtual machine | core | medium | Execute compiled programs as a list of simple instructions that operate on an operand stack. |
| T0637 | Three-address code generation | core | medium | Translate expressions into simple instructions with at most one operator each, as a compiler intermediate form. |
| T0638 | Basic block construction | core | high | Divide a linear instruction list into straight-line blocks connected by jumps, for program analysis. |
| T0639 | Constant folding | core | medium | Evaluate expressions whose operands are all constants at compile time instead of at run time. |
| T0640 | Constant propagation | core | high | Replace variables known to hold a constant with that constant to enable further simplification. |
| T0641 | Dead code elimination | core | high | Remove instructions whose results are never used, making the program smaller and faster. |
| T0642 | Common subexpression elimination | core | high | Avoid recomputing an expression that was already computed with the same operands. |
| T0643 | Copy propagation | core | high | Replace uses of a variable that is a plain copy of another with the original variable. |
| T0644 | Peephole optimization | core | high | Improve generated code by replacing short instruction sequences with faster equivalent ones. |
| T0645 | Strength reduction | advanced | high | Replace expensive operations like multiplication with cheaper ones like addition or shifts. |
| T0646 | Loop-invariant code motion | advanced | high | Move computations that give the same result on every iteration out of a loop. |
| T0647 | Loop unrolling | advanced | medium | Reduce loop overhead by repeating the loop body several times per iteration. |
| T0648 | Function inlining | core | medium | Replace a function call with the body of the called function to remove call overhead. |
| T0649 | Liveness analysis | advanced | high | Compute which variables hold values that may still be used later, for register allocation and dead code removal. |
| T0650 | Reaching definitions analysis | advanced | high | Determine which assignments to a variable may reach each point in a program. |
| T0651 | Dominator computation | advanced | high | Find for each block which blocks must be passed through on every path from the entry. |
| T0652 | SSA construction with phi functions | advanced | high | Rewrite a program so each variable is assigned exactly once, inserting merge functions where control flow joins. |
| T0653 | Register allocation by graph coloring | advanced | high | Assign program variables to a limited number of CPU registers so simultaneously live variables never share one. |
| T0654 | Linear scan register allocation | advanced | high | Assign variables to registers quickly by scanning their live intervals in order of start. |
| T0655 | Inline caching | advanced | high | Speed up dynamic method lookup by caching the result at each call site for the last seen type. |

#### Regex automata (10)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0656 | DFA simulation | core | medium | Recognize a regular language by moving through states on each input symbol with a transition table. |
| T0657 | Thompson's construction | advanced | high | Convert a regular expression into an equivalent nondeterministic automaton built from small fragments. |
| T0658 | Thompson NFA simulation | advanced | high | Match a regular expression in linear time by tracking the set of all possible automaton states at once. |
| T0659 | Subset construction | advanced | high | Convert a nondeterministic automaton into an equivalent deterministic one whose states are sets of original states. |
| T0660 | Hopcroft's DFA minimization | advanced | high | Reduce a deterministic automaton to the smallest equivalent one by merging indistinguishable states. |
| T0661 | Backtracking regex matcher | core | medium | Match a simple regular expression with literals, dot, star, caret and dollar using recursion. |
| T0662 | Pike VM | advanced | high | Match regular expressions in linear time with submatch capture using a thread list virtual machine. |
| T0663 | Brzozowski derivatives | advanced | high | Match regular expressions by repeatedly computing the expression that matches the rest after consuming a character. |
| T0664 | Turing machine simulator | core | medium | Simulate the abstract machine that defines what is computable using a tape, head and state table. |
| T0665 | Pushdown automaton | advanced | medium | Recognize context-free languages using a finite state machine with a stack. |

#### Functional techniques (15)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0666 | Trampoline | advanced | high | Run deeply recursive tail calls without growing the call stack by returning thunks to a loop. |
| T0667 | Continuation-passing style | advanced | high | Make control flow explicit by passing each function a callback that receives its result. |
| T0668 | Currying | core | medium | Transform a function of several arguments into a chain of single-argument functions for partial application. |
| T0669 | Y combinator | advanced | high | Achieve recursion for anonymous functions without any function referring to itself by name. |
| T0670 | Thunks and lazy evaluation | core | medium | Delay a computation until its value is needed and compute it at most once. |
| T0671 | Lazy infinite streams | advanced | medium | Represent infinite sequences by pairing a head value with a delayed computation of the rest. |
| T0672 | Maybe monad | advanced | high | Chain computations that may fail without repeated checks, short-circuiting on the first missing value. |
| T0673 | State monad | advanced | high | Thread a changing state through pure functions without passing it explicitly at each call. |
| T0674 | Church numerals | advanced | high | Represent natural numbers and arithmetic purely as functions in the lambda calculus. |
| T0675 | SKI combinator calculus | advanced | high | Express any computable function using only three basic combinators with no variables. |
| T0676 | Beta reduction | advanced | high | Evaluate lambda calculus terms by repeatedly substituting arguments into function bodies. |
| T0677 | De Bruijn indices | advanced | high | Represent bound variables by numbers counting enclosing binders, avoiding name capture. |
| T0678 | Hindley-Milner type inference | advanced | high | Infer the most general types of expressions without annotations using unification of type variables. |
| T0679 | Robinson unification | advanced | high | Find a substitution that makes two symbolic terms identical, as used in logic programming and type inference. |
| T0680 | SLD resolution | advanced | high | Answer queries against facts and rules by depth-first goal matching with backtracking, as in Prolog. |

#### Memory management (12)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0681 | Reference counting | core | medium | Free objects automatically as soon as nothing refers to them by tracking the number of references. |
| T0682 | Cycle collection by trial deletion | advanced | high | Find and free groups of objects that only refer to each other, which plain reference counting misses. |
| T0683 | Mark-and-sweep garbage collection | core | medium | Reclaim memory by marking all objects reachable from roots and freeing the rest. |
| T0684 | Tri-color marking | advanced | high | Allow incremental or concurrent garbage collection by classifying objects as white, gray or black. |
| T0685 | Cheney's copying collector | advanced | high | Reclaim memory by copying live objects to a fresh region, compacting them as a side effect. |
| T0686 | Mark-compact garbage collection | advanced | high | Reclaim memory and remove fragmentation by sliding live objects together after marking. |
| T0687 | Generational garbage collection | advanced | high | Collect young objects frequently and old objects rarely, since most objects die young. |
| T0688 | Card marking write barrier | advanced | high | Track old-to-young pointers so a young-generation collection need not scan the whole old generation. |
| T0689 | Bump pointer allocation | core | medium | Allocate memory very fast by advancing an offset into a contiguous free region. |
| T0690 | Arena allocation | core | medium | Allocate many objects from one region and free them all at once to avoid per-object bookkeeping. |
| T0691 | String interning | core | medium | Store a single copy of each distinct string so equality checks become identity checks and memory is saved. |
| T0692 | Hash consing | advanced | high | Share structurally identical immutable values so each distinct structure exists only once in memory. |

</details>

<details>
<summary><b>Security and encoding</b> (122)</summary>

#### Classical ciphers (24)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0693 | Caesar cipher | intro | medium | Encrypts text by shifting each letter a fixed number of places down the alphabet. |
| T0694 | ROT13 | intro | medium | Obscures text by rotating letters 13 places, so applying it twice restores the original. |
| T0695 | Atbash cipher | intro | medium | Encrypts text by replacing each letter with its mirror letter from the reversed alphabet. |
| T0696 | Affine cipher | core | medium | Encrypts letters with the map ax+b mod 26 and decrypts them using the modular inverse of a. |
| T0697 | Vigenère cipher | intro | medium | Encrypts text with a repeating keyword so each letter gets a different alphabet shift. |
| T0698 | Autokey cipher | core | medium | Encrypts text like the Vigenère cipher but extends the key with the plaintext itself to avoid key repetition. |
| T0699 | Playfair cipher | core | medium | Encrypts pairs of letters using a 5x5 keyed letter grid with row, column, and rectangle rules. |
| T0700 | Rail fence cipher | intro | medium | Encrypts text by writing it in a zigzag over several rows and reading the rows in order. |
| T0701 | Columnar transposition cipher | core | medium | Encrypts text by writing it in rows under a keyword and reading the columns in alphabetical key order. |
| T0702 | One-time pad | core | medium | Encrypts by XORing data with a truly random key as long as the message, giving perfect secrecy if the key is never reused. |
| T0703 | Frequency analysis | core | medium | Breaks substitution ciphers by matching ciphertext letter frequencies to known language frequencies, such as E being most common. |
| T0704 | Enigma machine (simplified rotor stepping) | advanced | high | Simulates the World War II Enigma cipher machine, where stepping rotors change the letter substitution after every keypress. |
| T0705 | Kasiski examination | advanced | high | Estimates a Vigenère key length from the distances between repeated substrings in ciphertext. |
| T0706 | Simple substitution cipher | intro | medium | Encrypts text by replacing each letter with another according to a secret permuted alphabet. |
| T0707 | Polybius square | core | medium | Encodes letters as row and column coordinates in a 5x5 grid for signaling or encryption. |
| T0708 | Bifid cipher | advanced | high | Encrypts text by fractionating letters into grid coordinates, mixing the coordinate streams, and recombining them. |
| T0709 | Hill cipher | core | medium | Encrypts blocks of letters by multiplying them with an invertible key matrix modulo 26. |
| T0710 | Beaufort cipher | core | medium | A reciprocal Vigenère variant that encrypts by subtracting the plaintext letter from the key letter. |
| T0711 | ADFGVX cipher | advanced | high | World War I German field cipher combining a 6x6 grid substitution with columnar transposition. |
| T0712 | Scytale | intro | medium | Ancient transposition cipher that writes text around a rod of fixed diameter and reads it lengthwise. |
| T0713 | Bacon's cipher | intro | medium | Hides a message by encoding each letter as a five-symbol A/B pattern for steganography. |
| T0714 | Running key cipher | core | medium | A Vigenère variant whose key is a long passage of text, such as a book, as long as the message. |
| T0715 | Index of coincidence | advanced | high | Measures how likely two random letters in a text match, used to detect polyalphabetic ciphers and estimate key length. |
| T0716 | Trithemius cipher | core | medium | Encrypts by shifting each successive letter one more place than the previous letter. |

#### Modern cryptography (32)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0717 | RSA (toy) | core | high | Public-key encryption where anyone can encrypt with (n, e) but only the holder of d can decrypt. |
| T0718 | Diffie-Hellman key exchange | core | high | Lets two parties agree on a shared secret over a public channel without ever sending the secret. |
| T0719 | ElGamal encryption | advanced | high | Public-key encryption based on Diffie-Hellman that encrypts a message as a pair using a random ephemeral exponent. |
| T0720 | HMAC | core | high | Authenticates a message with a secret key so tampering or forgery can be detected. |
| T0721 | PBKDF2 | core | high | Derives a cryptographic key from a password by iterating HMAC many times to slow brute-force guessing. |
| T0722 | Salted password hashing | intro | medium | Stores passwords as hashes with a random per-user value so identical passwords differ and precomputed tables fail. |
| T0723 | Constant-time comparison | core | high | Compares secrets without early exit so response time does not reveal how many bytes matched. |
| T0724 | Shamir's secret sharing | advanced | high | Splits a secret into n shares so any k shares reconstruct it but fewer reveal nothing. |
| T0725 | TOTP (time-based one-time password) | core | high | Generates short-lived numeric login codes from a shared secret and the current time for two-factor authentication. |
| T0726 | Feistel network | advanced | high | Block-cipher structure that builds an invertible encryption from any round function, as used in DES. |
| T0727 | Proof of work | core | medium | Makes producing a valid block costly by requiring a nonce whose hash meets a difficulty target, as in Bitcoin. |
| T0728 | Merkle tree | core | high | Commits to many data blocks with one root hash so membership and integrity can be proven efficiently. |
| T0729 | Lamport one-time signature | advanced | high | Signs a message using hash preimages so the signature is verifiable but each key is safe for only one use. |
| T0730 | AES S-box generation | advanced | high | Builds the AES byte substitution table from multiplicative inverses in GF(2^8) plus an affine transform. |
| T0731 | Cipher block chaining (CBC) mode | core | high | Chains block encryptions so identical plaintext blocks produce different ciphertext, unlike electronic codebook mode. |
| T0732 | Initialization vector (nonce) | core | medium | Adds a fresh random or unique value to each encryption so repeated messages encrypt differently. |
| T0733 | Hash chain (S/Key) | advanced | high | Creates a sequence of one-time passwords by repeated hashing, used in reverse order so a stolen one is useless. |
| T0734 | Schnorr identification protocol | advanced | high | Lets a prover show knowledge of a discrete logarithm without revealing it, a zero-knowledge identification protocol. |
| T0735 | RSA blind signature | advanced | high | Lets a signer sign a message without seeing it, used for anonymous digital cash and voting. |
| T0736 | RSA digital signature | core | high | Proves a message came from the private-key holder by exponentiating its hash with the private exponent. |
| T0737 | RC4 | core | high | Stream cipher that generates a keystream from a key-scheduled byte permutation, once used in WEP and TLS. |
| T0738 | Tiny Encryption Algorithm (TEA) | advanced | high | A compact block cipher that encrypts 64-bit blocks with 32 rounds of shifts, additions, and XORs. |
| T0739 | ChaCha20 quarter round | advanced | high | Core mixing step of the ChaCha20 stream cipher used to generate keystream in modern TLS. |
| T0740 | SHA-256 | advanced | high | Cryptographic hash producing a 256-bit digest that is infeasible to invert or collide. |
| T0741 | Elliptic-curve Diffie-Hellman (toy) | advanced | high | Agrees on a shared secret using scalar multiplication of points on an elliptic curve over a finite field. |
| T0742 | CBC-MAC | advanced | high | Produces a message authentication tag by chaining block-cipher encryptions over the message. |
| T0743 | Counter (CTR) mode | core | high | Turns a block cipher into a stream cipher by encrypting successive counter values to make a keystream. |
| T0744 | PKCS#7 padding | core | medium | Pads data to a full block length in a way that can be unambiguously removed after decryption. |
| T0745 | Commitment scheme (hash commitment) | core | high | Lets someone lock in a value now and reveal it later so it cannot be changed or guessed early. |
| T0746 | Birthday attack | advanced | high | Finds hash collisions in about the square root of the output space by storing and comparing many hashes. |
| T0747 | Paillier cryptosystem | advanced | high | Public-key encryption where multiplying ciphertexts adds the underlying plaintexts. |
| T0748 | Challenge-response authentication | core | high | Authenticates a party by having it prove knowledge of a secret through a keyed response to a fresh random challenge. |

#### Hashing checksums (23)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0749 | Luhn algorithm | intro | high | Validates credit card and ID numbers by catching single-digit typos and most adjacent swaps. |
| T0750 | ISBN-10 / ISBN-13 check digit | intro | high | Validates book ISBNs by computing a weighted check digit that detects transcription errors. |
| T0751 | Verhoeff algorithm | advanced | high | Check-digit scheme based on the dihedral group D5 that detects all single errors and adjacent transpositions. |
| T0752 | Damm algorithm | advanced | high | Check-digit scheme using a totally antisymmetric quasigroup table to catch all single-digit and adjacent swap errors. |
| T0753 | Parity bit | intro | medium | Adds one bit so the number of 1 bits is even, detecting any single-bit transmission error. |
| T0754 | Internet checksum | core | high | Detects corruption in IP, TCP, and UDP headers using a ones' complement sum of 16-bit words. |
| T0755 | Fletcher's checksum | core | high | Position-sensitive checksum that detects errors and byte reorderings more cheaply than a CRC. |
| T0756 | Adler-32 | core | high | Fast checksum used in zlib to detect accidental data corruption. |
| T0757 | CRC-32 | core | high | Detects accidental changes in files and network frames using the remainder of polynomial division. |
| T0758 | Hamming(7,4) code | core | high | Encodes 4 data bits into 7 bits so any single-bit error can be located and corrected. |
| T0759 | FNV-1a hash | core | medium | Fast non-cryptographic hash for hash tables with good dispersion on short strings. |
| T0760 | djb2 hash | core | medium | Simple string hash by Dan Bernstein, used for hash tables. |
| T0761 | Jenkins one-at-a-time hash | advanced | medium | Non-cryptographic hash by Bob Jenkins giving good avalanche behavior for hash table lookups. |
| T0762 | MurmurHash3 finalizer | advanced | high | Bit-mixing step that makes each input bit affect every output bit, finishing the MurmurHash3 hash. |
| T0763 | Polynomial string hash | core | medium | Maps a string to an integer as a polynomial in a base mod a prime for fast comparison and hashing. |
| T0764 | Zobrist hashing | advanced | high | Hashes board game positions so moves update the hash incrementally for transposition tables. |
| T0765 | UUID version 4 generation | intro | medium | Generates a 128-bit random identifier that is practically unique without coordination. |
| T0766 | UPC check digit | intro | high | Validates retail product barcodes by computing a weighted mod-10 check digit. |
| T0767 | IBAN mod-97 check | core | high | Validates international bank account numbers using a mod-97 check after moving and converting letters. |
| T0768 | Knuth multiplicative hashing | core | high | Maps integer keys to table slots by multiplying by a constant near 2^w over the golden ratio and taking high bits. |
| T0769 | Universal hashing | advanced | high | Chooses a hash function at random from a family so any two keys collide with low probability. |
| T0770 | Pearson hashing | advanced | medium | Fast 8-bit hash using a lookup table permutation, suited to small processors. |
| T0771 | Two-dimensional parity | core | medium | Adds row and column parity bits so a single-bit error can be located and corrected. |

#### Compression encoding (28)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0772 | Huffman coding | core | high | Builds an optimal prefix code giving shorter bit strings to more frequent symbols for lossless compression. |
| T0773 | Run-length encoding | intro | low | Compresses data with long runs of repeated values by storing each value with its repeat count. |
| T0774 | LZ77 | advanced | high | Lossless compression that replaces repeated substrings with back-references into a sliding window. |
| T0775 | LZ78 | advanced | high | Lossless compression that builds a dictionary of phrases and encodes each new phrase as a known phrase plus one character. |
| T0776 | LZW compression | core | high | Lossless dictionary compression used in GIF and Unix compress, outputting codes for a growing phrase table. |
| T0777 | Burrows-Wheeler transform | advanced | high | Reversibly rearranges text so equal characters cluster, making it easier to compress, as in bzip2. |
| T0778 | Move-to-front transform | core | high | Turns locally repeated symbols into small integers to improve entropy coding after the Burrows-Wheeler transform. |
| T0779 | Delta encoding | intro | medium | Stores differences between successive values so slowly changing data becomes small numbers that compress well. |
| T0780 | Base64 encoding | intro | medium | Represents binary data as printable ASCII text for email, URLs, and embedding in JSON or HTML. |
| T0781 | Base58 encoding | core | medium | Encodes binary data as text without ambiguous characters like 0, O, I, and l, as in Bitcoin addresses. |
| T0782 | Base32 encoding | core | medium | Encodes binary data as case-insensitive text using 32 symbols, used for TOTP secrets and onion addresses. |
| T0783 | Varint (LEB128) | core | high | Encodes integers in a variable number of bytes so small numbers take one byte, as in Protocol Buffers and WebAssembly. |
| T0784 | Zigzag encoding | core | high | Maps signed integers to unsigned so small negative numbers also get short variable-length encodings. |
| T0785 | UTF-8 encoding | core | medium | Encodes Unicode code points as 1 to 4 bytes, ASCII compatible and self-synchronizing. |
| T0786 | Elias gamma coding | advanced | high | Universal code for positive integers that needs no known upper bound, writing the length in unary then the binary digits. |
| T0787 | Golomb-Rice coding | advanced | high | Compresses geometrically distributed integers by coding a quotient in unary and remainder in binary, as in FLAC. |
| T0788 | Arithmetic coding | advanced | high | Compresses a message into one fraction by narrowing an interval according to symbol probabilities, approaching entropy. |
| T0789 | Shannon-Fano coding | core | high | Builds a prefix code by recursively splitting symbols sorted by frequency into halves of near equal total. |
| T0790 | Percent-encoding | intro | medium | Escapes unsafe or reserved characters in URLs as a percent sign followed by two hex digits. |
| T0791 | Morse code | intro | medium | Encodes letters as sequences of short and long signals for telegraph and radio transmission. |
| T0792 | Fibonacci coding | advanced | high | Universal integer code using Zeckendorf sums of Fibonacci numbers, ending each codeword with 11. |
| T0793 | Canonical Huffman code | advanced | high | Assigns Huffman code bits using only code lengths so the codebook can be transmitted compactly, as in DEFLATE. |
| T0794 | Asymmetric numeral systems (rANS) | advanced | high | Entropy coder by Jarek Duda, used in Zstandard, that packs symbols into one integer state near the entropy limit. |
| T0795 | Punycode | advanced | high | Encodes Unicode domain names into ASCII so internationalized domain names work in DNS. |
| T0796 | UTF-16 surrogate pairs | core | medium | Encodes Unicode code points above 0xFFFF in UTF-16 as two 16-bit units. |
| T0797 | Manchester encoding | core | high | Encodes each bit as a mid-bit transition so the receiver can recover the clock, as in 10 Mbit Ethernet. |
| T0798 | Shannon entropy | core | high | Measures the average information per symbol in bits, the lower limit for lossless compression. |
| T0799 | Ascii85 encoding | core | medium | Binary-to-text encoding used in PostScript and PDF that is more compact than Base64. |

#### Pseudorandomness (15)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0800 | Linear congruential generator | core | medium | Generates pseudorandom numbers with the recurrence x = (a x + c) mod m. |
| T0801 | Middle-square method | intro | medium | Early pseudorandom generator by von Neumann that squares a number and keeps the middle digits. |
| T0802 | Xorshift | core | medium | Fast pseudorandom generator by Marsaglia using only XORs and bit shifts. |
| T0803 | Mersenne Twister | advanced | high | Widely used pseudorandom generator with period 2^19937-1, the default in Python's random module. |
| T0804 | PCG random number generator | advanced | medium | Pseudorandom generator by O'Neill that applies an output permutation to an LCG state for better statistical quality. |
| T0805 | Park-Miller (Lehmer) generator | core | medium | Multiplicative pseudorandom generator x = 16807 x mod (2^31 - 1), the minimal standard. |
| T0806 | Blum Blum Shub | advanced | high | Cryptographically secure pseudorandom bit generator based on squaring modulo a product of two primes. |
| T0807 | Von Neumann extractor | core | high | Turns a biased but independent bit source into unbiased bits by mapping 01 and 10 and discarding 00 and 11. |
| T0808 | Linear-feedback shift register | core | medium | Generates pseudorandom bit sequences of maximal length from XOR feedback taps, used in hardware, scramblers, and CRCs. |
| T0809 | Wichmann-Hill generator | core | medium | Pseudorandom generator combining three small multiplicative generators for a longer period, used in old Python and Excel. |
| T0810 | SplitMix64 | advanced | medium | Fast 64-bit pseudorandom generator often used to seed others, adding a golden-ratio increment and mixing the result. |
| T0811 | xoshiro256** | advanced | medium | Modern fast pseudorandom generator by Blackman and Vigna using XOR, shift, and rotate on 256 bits of state. |
| T0812 | Lagged Fibonacci generator | advanced | medium | Pseudorandom generator where each value combines two earlier values at fixed lags, as in Knuth's subtractive generator. |
| T0813 | Multiply-with-carry | advanced | medium | Marsaglia's pseudorandom generator with a carry term giving very long periods cheaply. |
| T0814 | Halton sequence | core | high | Produces evenly spread quasi-random points for quasi-Monte Carlo integration with lower error than random samples. |

</details>

<details>
<summary><b>Machine learning</b> (393)</summary>

#### Supervised (44)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0815 | Linear regression (normal equation) | core | medium | Fits a linear model that minimizes the sum of squared prediction errors in closed form. |
| T0816 | Simple linear regression (least squares line) | intro | medium | Fits a straight line to two-variable data by minimizing squared vertical errors. |
| T0817 | Linear regression by gradient descent | core | medium | Fits a linear model by iteratively reducing mean squared error with gradient steps. |
| T0818 | ADALINE (Widrow-Hoff delta rule) | core | medium | Trains a linear unit online by moving weights to reduce squared error after each example. |
| T0819 | Logistic regression | core | medium | Classifies binary outcomes by modeling the class probability as a sigmoid of a linear score. |
| T0820 | Iteratively reweighted least squares | advanced | high | Fits generalized linear models such as logistic regression by repeatedly solving weighted least squares problems. |
| T0821 | Perceptron | core | medium | Learns a linear separator for two classes by correcting weights on misclassified examples. |
| T0822 | k-nearest neighbors | core | low | Classifies a point by majority vote among the k closest training examples. |
| T0823 | Nearest centroid classifier | core | low | Classifies a point by the class whose mean training vector is closest. |
| T0824 | Gaussian naive Bayes | core | medium | Classifies by combining class priors with per-feature normal likelihoods under a feature independence assumption. |
| T0825 | Multinomial naive Bayes | core | medium | Classifies documents from word counts using class priors and smoothed per-class word probabilities. |
| T0826 | Bernoulli naive Bayes | core | medium | Classifies using per-class probabilities that each binary feature is present or absent. |
| T0827 | Decision tree (Gini impurity) | core | medium | Builds a tree of feature thresholds that splits data into increasingly pure class groups. |
| T0828 | ID3 (information gain) | core | medium | Builds a decision tree by splitting on the attribute with the highest information gain. |
| T0829 | C4.5 (gain ratio) | core | high | Builds a decision tree by splitting on information gain normalized by split information, avoiding bias toward many-valued attributes. |
| T0830 | Decision stump | core | medium | A one-split decision tree used as a weak learner in boosting. |
| T0831 | OneR (one rule) | core | medium | Builds a simple baseline classifier that uses only the single most predictive attribute. |
| T0832 | Random forest | core | medium | Reduces variance by averaging many decision trees trained on bootstrap samples with random feature subsets. |
| T0833 | Bagging | core | medium | Reduces the variance of a learner by training copies on bootstrap resamples and averaging their predictions. |
| T0834 | AdaBoost | core | high | Combines weak classifiers sequentially, upweighting misclassified examples, to build a strong classifier. |
| T0835 | Gradient boosting | core | medium | Builds an additive ensemble where each new weak model fits the residuals or negative gradient of the loss. |
| T0836 | XGBoost (second-order split gain) | advanced | high | Chooses tree splits and leaf values from gradient and Hessian sums with regularization for fast, accurate boosting. |
| T0837 | Stacking | core | medium | Combines several models by training a second-level model on their out-of-fold predictions. |
| T0838 | Linear support vector machine (Pegasos) | core | high | Finds a maximum-margin linear separator by stochastic subgradient descent on regularized hinge loss. |
| T0839 | Sequential minimal optimization | advanced | high | Trains a support vector machine by repeatedly solving the dual problem for two Lagrange multipliers at a time. |
| T0840 | Kernel trick (RBF kernel) | core | high | Computes inner products in an implicit high-dimensional feature space so linear methods learn nonlinear boundaries. |
| T0841 | Kernel perceptron | advanced | high | Learns nonlinear decision boundaries by running the perceptron in dual form with a kernel. |
| T0842 | Ridge regression | core | medium | Linear regression with an L2 penalty that shrinks coefficients to reduce overfitting and handle collinearity. |
| T0843 | Lasso (coordinate descent with soft thresholding) | core | high | L1-penalized regression that shrinks some coefficients exactly to zero for feature selection. |
| T0844 | Elastic net | core | high | Regression combining L1 and L2 penalties to get sparsity while handling correlated features. |
| T0845 | Bayesian linear regression | advanced | high | Computes a posterior distribution over linear regression weights, giving predictions with uncertainty. |
| T0846 | Gaussian process regression | advanced | high | Nonparametric Bayesian regression that predicts a mean and uncertainty for each input using a kernel covariance. |
| T0847 | Locally weighted regression (LOESS) | core | medium | Smooths noisy data by fitting a separate weighted linear fit around each query point. |
| T0848 | Fisher linear discriminant analysis | core | high | Finds the projection direction that maximizes between-class separation relative to within-class scatter. |
| T0849 | Quadratic discriminant analysis | core | high | Classifies using a separate multivariate normal model per class, giving quadratic decision boundaries. |
| T0850 | Polynomial regression (polynomial features) | core | low | Fits nonlinear curves with a linear model by adding powers and products of input features. |
| T0851 | Softmax regression | core | medium | Multiclass classifier giving class probabilities via a softmax of linear scores trained with cross-entropy. |
| T0852 | One-vs-rest | core | medium | Turns a binary classifier into a multiclass one by training one classifier per class against all others. |
| T0853 | One-vs-one | core | medium | Builds a multiclass classifier from binary classifiers trained on every pair of classes with majority voting. |
| T0854 | Quantile regression (pinball loss) | advanced | high | Estimates a conditional quantile such as the median instead of the mean, for prediction intervals. |
| T0855 | Isotonic regression (pool adjacent violators) | core | medium | Fits the best non-decreasing sequence to data in least squares, often used for probability calibration. |
| T0856 | Platt scaling | core | high | Calibrates classifier scores into probabilities by fitting a logistic function to held-out scores. |
| T0857 | Temperature scaling (calibration) | core | high | Calibrates a neural classifier's confidence by dividing its logits by a single fitted temperature. |
| T0858 | Split conformal prediction | advanced | high | Builds prediction intervals or sets with guaranteed coverage from residuals on a held-out calibration set. |

#### Unsupervised (27)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0859 | k-means clustering (Lloyd's algorithm) | core | medium | Partitions points into k clusters by minimizing within-cluster squared distance to cluster centers. |
| T0860 | k-means++ initialization | core | high | Chooses spread-out initial cluster centers that improve k-means results with an approximation guarantee. |
| T0861 | k-medoids (PAM) | core | medium | Clusters data using actual data points as cluster centers, robust to outliers and arbitrary distances. |
| T0862 | Fuzzy c-means | core | medium | Soft clustering where each point has graded membership in every cluster. |
| T0863 | DBSCAN | core | medium | Finds arbitrarily shaped clusters as dense regions and labels sparse points as noise. |
| T0864 | Agglomerative hierarchical clustering (single/complete linkage) | core | medium | Builds a hierarchy of clusters by repeatedly merging the two closest clusters. |
| T0865 | Gaussian mixture model (EM algorithm) | core | high | Fits a mixture of normal distributions by alternating soft assignments and weighted parameter updates to maximize likelihood. |
| T0866 | Principal component analysis | core | high | Finds orthogonal directions of maximum variance to reduce dimensionality while keeping most information. |
| T0867 | Kernel PCA | advanced | high | Performs principal component analysis in an implicit feature space to capture nonlinear structure. |
| T0868 | Classical multidimensional scaling | core | high | Embeds items in low dimensions so that their Euclidean distances match a given distance matrix. |
| T0869 | Independent component analysis (FastICA) | advanced | high | Separates mixed signals into statistically independent source signals. |
| T0870 | Latent semantic analysis | core | high | Uncovers latent topics by truncated SVD of a term-document matrix so related words and documents get similar vectors. |
| T0871 | t-SNE | advanced | high | Embeds high-dimensional data in 2D for visualization by preserving local neighbor similarities. |
| T0872 | Mean shift | core | medium | Finds clusters as density modes by repeatedly moving points to the weighted mean of nearby points. |
| T0873 | Spectral clustering | advanced | high | Clusters via eigenvectors of a graph Laplacian built from similarities, capturing non-convex clusters. |
| T0874 | Affinity propagation | advanced | high | Clusters data by passing messages between points to choose exemplars without fixing the number of clusters. |
| T0875 | Self-organizing map | core | high | Maps high-dimensional data onto a low-dimensional grid of prototypes that preserves topology. |
| T0876 | Hebbian learning rule | core | high | Strengthens connections between units that are active together, a model of synaptic learning. |
| T0877 | Oja's rule | advanced | high | A stabilized Hebbian rule whose weight vector converges to the first principal component. |
| T0878 | Apriori algorithm | core | medium | Mines frequent itemsets and association rules from transactions using downward-closure pruning. |
| T0879 | FP-growth | advanced | medium | Mines frequent itemsets without candidate generation by compressing transactions into a prefix tree. |
| T0880 | Isolation forest | core | high | Detects anomalies as points that random splits isolate in few steps. |
| T0881 | Local outlier factor | core | high | Scores outliers by comparing a point's local density to that of its neighbors. |
| T0882 | Silhouette score | core | medium | Measures clustering quality by comparing each point's cohesion within its cluster to separation from the nearest other cluster. |
| T0883 | Davies-Bouldin index | core | high | Scores a clustering by average worst-case ratio of within-cluster spread to between-cluster distance, lower being better. |
| T0884 | Elbow method | intro | medium | Chooses the number of clusters where adding clusters stops sharply reducing within-cluster error. |
| T0885 | Non-negative matrix factorization (multiplicative updates) | advanced | high | Factorizes a non-negative matrix into non-negative, parts-based factors, used for topics and parts. |

#### Model selection (20)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0886 | Train/test split | intro | medium | Estimates generalization by evaluating a model on data held out from training. |
| T0887 | k-fold cross-validation | core | medium | Estimates model performance by rotating which of k folds is held out and averaging the scores. |
| T0888 | Stratified k-fold cross-validation | core | medium | Cross-validation in which every fold keeps the same class proportions as the full dataset. |
| T0889 | Leave-one-out cross-validation | core | medium | Cross-validation using each single example as the test set once, nearly unbiased but costly. |
| T0890 | Time series cross-validation (walk-forward) | core | medium | Evaluates forecasting models by always training on the past and testing on the following period to avoid lookahead. |
| T0891 | Grid search | core | medium | Tunes hyperparameters by evaluating every combination on a grid and choosing the best validation score. |
| T0892 | Random search (hyperparameters) | core | medium | Tunes hyperparameters by sampling random configurations, often more efficient than grid search. |
| T0893 | Successive halving (Hyperband) | advanced | high | Speeds hyperparameter search by giving small budgets to many configurations and repeatedly keeping only the best half. |
| T0894 | Bayesian optimization (expected improvement) | advanced | high | Optimizes expensive black-box functions by fitting a surrogate model and picking points that maximize expected improvement. |
| T0895 | Early stopping | core | medium | Prevents overfitting by halting training when validation performance stops improving. |
| T0896 | Forward stepwise feature selection | core | medium | Selects features greedily by adding, at each step, the feature that most improves the model. |
| T0897 | Recursive feature elimination | core | medium | Selects features by repeatedly fitting a model and removing the least important feature. |
| T0898 | Z-score standardization | intro | low | Rescales features to zero mean and unit variance so they are comparable in scale. |
| T0899 | Min-max scaling | intro | low | Rescales each feature linearly to a fixed range such as 0 to 1. |
| T0900 | One-hot encoding | intro | low | Represents categorical values as binary indicator vectors for use by numeric models. |
| T0901 | Target encoding | core | medium | Encodes categorical features by the smoothed mean target value of each category. |
| T0902 | Feature hashing (hashing trick) | core | medium | Maps an unbounded set of features into a fixed-size vector by hashing feature names to indices. |
| T0903 | SMOTE | core | high | Balances imbalanced classes by creating synthetic minority examples between neighboring minority points. |
| T0904 | Random oversampling and undersampling | core | medium | Balances classes by duplicating rare-class examples or discarding common-class examples. |
| T0905 | Class weighting | core | medium | Counteracts class imbalance by weighting each class's loss inversely to its frequency. |

#### Optimization (38)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0906 | Gradient descent | core | medium | Minimizes a differentiable function by repeatedly stepping opposite its gradient. |
| T0907 | Mini-batch stochastic gradient descent | core | medium | Scales gradient-based training to large data by estimating gradients on small random batches. |
| T0908 | Momentum (heavy ball) | core | medium | Accelerates gradient descent and damps oscillation by accumulating a velocity of past gradients. |
| T0909 | Nesterov accelerated gradient | core | high | Momentum variant that evaluates the gradient at a look-ahead point for faster, more stable convergence. |
| T0910 | AdaGrad | core | high | Adapts per-parameter learning rates by dividing by the root of accumulated squared gradients, good for sparse features. |
| T0911 | RMSProp | core | high | Adapts per-parameter learning rates by dividing by a decaying average of squared gradients. |
| T0912 | Adadelta | advanced | high | Adaptive optimizer that scales steps by ratios of running RMS of updates and gradients, removing the global learning rate. |
| T0913 | Adam | core | high | Combines momentum and RMSProp-style scaling with bias correction for robust stochastic optimization. |
| T0914 | AdamW | core | high | Adam variant that applies weight decay directly to parameters instead of through the gradient, improving regularization. |
| T0915 | AMSGrad | advanced | high | Adam variant that keeps the maximum of past squared-gradient averages to fix Adam's convergence issue. |
| T0916 | Nadam | advanced | high | Combines Adam with Nesterov look-ahead momentum. |
| T0917 | Lion optimizer | advanced | high | Memory-efficient optimizer that updates by the sign of an interpolated momentum, found by program search. |
| T0918 | Adafactor | advanced | high | Adaptive optimizer that saves memory by storing factored row and column statistics of squared gradients. |
| T0919 | LARS (layer-wise adaptive rate scaling) | advanced | high | Enables very large batch training by scaling each layer's step by the ratio of weight norm to gradient norm. |
| T0920 | LAMB optimizer | advanced | high | Combines Adam with layer-wise trust ratios to train with very large batches. |
| T0921 | Muon optimizer | advanced | high | Optimizes matrix parameters by orthogonalizing momentum updates with a Newton-Schulz iteration. |
| T0922 | Learning rate warmup | core | medium | Stabilizes early training by ramping the learning rate up from near zero over initial steps. |
| T0923 | Cosine annealing | core | medium | Smoothly decays the learning rate along a half cosine curve, optionally restarting, to converge well. |
| T0924 | Step decay schedule | core | low | Lowers the learning rate by a fixed factor every set number of epochs to refine convergence. |
| T0925 | Inverse square root schedule (Noam) | advanced | medium | Learning rate schedule from the original Transformer that warms up linearly then decays with the inverse square root of the step. |
| T0926 | One-cycle learning rate policy | core | medium | Cycles the learning rate up then down to speed training and act as regularization. |
| T0927 | Reduce learning rate on plateau | core | medium | Lowers the learning rate when a monitored validation metric stops improving. |
| T0928 | Gradient clipping by norm | core | high | Prevents exploding gradients by rescaling the gradient whenever its norm exceeds a threshold. |
| T0929 | L2 weight decay | core | medium | Penalizes large weights to reduce overfitting by shrinking weights each update. |
| T0930 | Backtracking line search (Armijo) | core | high | Chooses a step size that guarantees sufficient decrease of the objective in descent methods. |
| T0931 | Newton's method for optimization | core | medium | Finds minima by stepping with the inverse Hessian times the gradient, converging quadratically near the optimum. |
| T0932 | Gauss-Newton method | advanced | high | Solves nonlinear least squares by repeatedly linearizing residuals and solving a linear least squares step. |
| T0933 | Levenberg-Marquardt algorithm | advanced | high | Solves nonlinear least squares by blending Gauss-Newton and gradient descent with an adaptive damping factor. |
| T0934 | BFGS | advanced | high | Quasi-Newton optimizer that builds an inverse Hessian approximation from successive gradient differences. |
| T0935 | L-BFGS | advanced | high | Quasi-Newton optimization that approximates the inverse Hessian from only a few recent gradient differences. |
| T0936 | Coordinate descent | core | medium | Minimizes a multivariable function by optimizing one coordinate at a time while the others stay fixed. |
| T0937 | Subgradient method | core | high | Minimizes convex but non-differentiable functions by stepping along any subgradient with decreasing steps. |
| T0938 | Projected gradient descent | core | medium | Minimizes a function over a constraint set by taking gradient steps and projecting back onto the set. |
| T0939 | Proximal gradient descent (ISTA) | advanced | high | Minimizes smooth plus nonsmooth objectives such as lasso by alternating gradient steps and proximal shrinkage. |
| T0940 | Frank-Wolfe algorithm | advanced | high | Projection-free constrained optimization that moves toward the best vertex of the feasible set under a linear approximation. |
| T0941 | ADMM | advanced | high | Solves constrained or split convex problems by alternating minimization over blocks with dual variable updates. |
| T0942 | Simplex method (linear programming) | core | high | Solves linear programs by moving between vertices of the feasible region to optimize a linear objective. |
| T0943 | Multiplicative weights update (Hedge) | advanced | high | Combines expert advice online with low regret by exponentially downweighting experts that incur loss. |

#### Metaheuristics (14)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0944 | Hill climbing | core | medium | Local search that repeatedly moves to a better neighboring solution until no neighbor improves. |
| T0945 | Random-restart hill climbing | core | medium | Escapes local optima by running hill climbing from many random starts and keeping the best result. |
| T0946 | Simulated annealing | core | high | Global optimization that sometimes accepts worse moves with a probability that decreases as a temperature cools. |
| T0947 | Tabu search | core | high | Local search that forbids recently visited moves to escape local optima. |
| T0948 | Genetic algorithm | core | medium | Optimizes by evolving a population through selection, crossover, and mutation inspired by natural evolution. |
| T0949 | Roulette wheel selection | core | medium | Selects parents in a genetic algorithm with probability proportional to their fitness. |
| T0950 | Tournament selection | core | low | Selects parents in a genetic algorithm by picking the best of a small random group. |
| T0951 | Evolution strategy ((1+1)-ES, one-fifth rule) | advanced | high | Optimizes continuous functions by mutating a solution with Gaussian noise and adapting step size from the success rate. |
| T0952 | CMA-ES | advanced | high | Evolution strategy that adapts the covariance of a multivariate normal search distribution to the objective landscape. |
| T0953 | Cross-entropy method | advanced | high | Optimizes by sampling candidates, selecting an elite fraction, and refitting the sampling distribution to the elites. |
| T0954 | Differential evolution | advanced | high | Population-based optimizer that creates candidates by adding scaled differences between population members. |
| T0955 | Particle swarm optimization | core | high | Optimizes a function with candidate particles that move toward their own and the swarm's best positions. |
| T0956 | Ant colony optimization | advanced | high | Finds good paths or tours by simulating ants that deposit and follow evaporating pheromone trails. |
| T0957 | Nelder-Mead method | core | high | Derivative-free minimization by reflecting, expanding, and contracting a simplex of points. |

#### Neural building blocks (42)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T0958 | Multilayer perceptron forward pass | core | medium | Computes a neural network's output through layered affine transforms and nonlinearities, a universal function approximator. |
| T0959 | Backpropagation | core | high | Computes gradients of a loss with respect to all network weights via the chain rule for training. |
| T0960 | Reverse-mode automatic differentiation | advanced | high | Computes exact derivatives of a program's output with respect to all inputs in one backward sweep over recorded operations. |
| T0961 | Gradient checking | core | medium | Verifies analytic gradients by comparing them with centered finite-difference estimates. |
| T0962 | Backpropagation through time | advanced | high | Trains recurrent networks by unrolling them over time and backpropagating gradients through every step. |
| T0963 | ReLU | intro | low | Nonlinear activation that passes positive values and zeros negatives, easing deep network training. |
| T0964 | Leaky ReLU | core | low | Activation like ReLU but with a small negative slope to avoid dead units. |
| T0965 | ELU | core | low | Activation that is identity for positives and a saturating exponential for negatives, pushing mean activations toward zero. |
| T0966 | Sigmoid function | intro | low | Maps any real number into the range 0 to 1, used for probabilities and gating. |
| T0967 | Tanh activation | intro | low | Zero-centered activation that squashes inputs into the range -1 to 1. |
| T0968 | GELU | advanced | high | Smooth activation weighting inputs by the normal CDF, standard in Transformers. |
| T0969 | Swish (SiLU) | core | medium | Smooth self-gated activation x times sigmoid(x), used in modern networks. |
| T0970 | SwiGLU | advanced | high | Gated feed-forward layer multiplying a Swish-activated projection with a linear projection, used in modern LLMs. |
| T0971 | Numerically stable softmax | core | medium | Turns scores into a probability distribution without overflow by subtracting the maximum first. |
| T0972 | Log-sum-exp trick | core | high | Computes the log of a sum of exponentials without overflow or underflow. |
| T0973 | Cross-entropy loss | core | medium | Classification loss measuring the negative log probability assigned to the true class. |
| T0974 | Binary cross-entropy loss | core | medium | Loss for binary classification measuring negative log-likelihood of 0/1 labels under predicted probabilities. |
| T0975 | Mean squared error loss | intro | low | Regression loss that averages squared differences between predictions and targets. |
| T0976 | Huber loss | core | high | Robust regression loss that is quadratic for small errors and linear for large ones, reducing outlier influence. |
| T0977 | Hinge loss | core | high | Margin-based classification loss that penalizes predictions not on the correct side by at least one. |
| T0978 | Dropout (inverted) | core | high | Regularizes networks by randomly zeroing activations during training and rescaling to keep expected values. |
| T0979 | Batch normalization | core | high | Normalizes each feature over the mini-batch to stabilize and speed up training, with learned scale and shift. |
| T0980 | Layer normalization | core | high | Normalizes across features within each example, stabilizing training of RNNs and Transformers. |
| T0981 | RMSNorm | advanced | high | Simplified layer normalization that rescales by the root mean square without centering, used in LLMs. |
| T0982 | Group normalization | advanced | high | Normalizes activations over groups of channels per example, working well with small batches. |
| T0983 | Instance normalization | advanced | high | Normalizes each channel of each example separately, widely used in style transfer. |
| T0984 | Xavier/Glorot initialization | core | high | Initializes weights with variance scaled by fan-in and fan-out to keep signal variance stable across layers. |
| T0985 | He initialization | core | high | Initializes ReLU network weights with variance two over fan-in to preserve activation variance. |
| T0986 | 2D convolution (convolutional layer) | core | medium | Applies a learned sliding filter over an image to detect local patterns with shared weights. |
| T0987 | Dilated convolution | advanced | high | Convolution with gaps between filter taps that enlarges the receptive field without extra parameters. |
| T0988 | Transposed convolution | advanced | high | Learned upsampling layer that maps a small feature map to a larger one, as in decoders and GANs. |
| T0989 | Depthwise separable convolution | advanced | high | Factorizes convolution into per-channel spatial filtering and 1x1 channel mixing to cut computation. |
| T0990 | im2col | advanced | high | Rearranges image patches into matrix columns so convolution becomes one fast matrix multiplication. |
| T0991 | Max pooling | core | low | Downsamples feature maps by taking the maximum in each window, adding small translation invariance. |
| T0992 | Average pooling | core | low | Downsamples feature maps by averaging each window. |
| T0993 | Residual connection | core | high | Adds a layer's input to its output so very deep networks can be trained easily. |
| T0994 | Squeeze-and-excitation block | advanced | high | Recalibrates channel importance by gating each channel with weights computed from global pooled features. |
| T0995 | Embedding lookup | core | medium | Maps discrete token ids to learned dense vectors. |
| T0996 | Vanilla recurrent neural network | core | medium | Processes sequences by updating a hidden state from each input and the previous state. |
| T0997 | LSTM cell | core | high | Recurrent cell with gated memory that learns long-range dependencies and mitigates vanishing gradients. |
| T0998 | GRU cell | core | high | Simplified gated recurrent cell that learns long-range dependencies with update and reset gates. |
| T0999 | Hopfield network | core | high | Stores binary patterns as stable states and recalls a full pattern from a noisy or partial version. |

#### Sequence models transformers (21)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1000 | Scaled dot-product attention | core | high | Lets each position gather information from other positions weighted by query-key similarity, the core of Transformers. |
| T1001 | Multi-head attention | core | high | Runs several attention operations in parallel subspaces so the model attends to different relations at once. |
| T1002 | Causal attention mask | core | high | Prevents a position from attending to future tokens so a model can be trained autoregressively. |
| T1003 | Sinusoidal positional encoding | core | high | Injects token position information into Transformer inputs using sines and cosines of varying frequencies. |
| T1004 | Rotary position embedding | advanced | high | Encodes positions by rotating query and key vector pairs so their dot products depend on relative position. |
| T1005 | ALiBi | advanced | high | Encodes position by adding a head-specific linear distance penalty to attention scores, aiding length extrapolation. |
| T1006 | KV cache | core | high | Speeds autoregressive generation by reusing stored keys and values of past tokens instead of recomputing them. |
| T1007 | Online softmax (FlashAttention tiling) | advanced | high | Computes exact attention in tiles with a running max and sum so the full score matrix is never stored. |
| T1008 | Mixture of experts (top-k gating) | advanced | high | Routes each token to a few expert networks chosen by a learned gate, scaling capacity at fixed compute. |
| T1009 | Weight tying | core | high | Shares the input embedding matrix with the output projection to cut parameters and improve language models. |
| T1010 | Sliding window attention | advanced | high | Limits each token to attending within a fixed recent window for linear cost on long sequences. |
| T1011 | Grouped-query attention | advanced | high | Shares key and value heads across groups of query heads to shrink the KV cache with little quality loss. |
| T1012 | Multi-head latent attention | advanced | high | Compresses keys and values into a small shared latent vector per token to drastically shrink the KV cache. |
| T1013 | Transformer block | core | high | The repeated unit of Transformer models combining self-attention and a feed-forward network with residuals and normalization. |
| T1014 | Additive attention (Bahdanau) | advanced | high | Lets a sequence-to-sequence decoder focus on relevant encoder states using a learned alignment score. |
| T1015 | Cross-attention | core | high | Lets one sequence attend to another, such as a decoder reading encoder outputs or text conditioning an image model. |
| T1016 | Linear attention | advanced | high | Replaces softmax attention with a kernel feature map so cost grows linearly with sequence length. |
| T1017 | Selective state space scan (Mamba) | advanced | high | Models long sequences in linear time with an input-dependent recurrent state space layer. |
| T1018 | Next-token prediction (causal language modeling) | core | medium | Trains a language model by predicting each token from all previous tokens. |
| T1019 | Masked language modeling (BERT masking) | core | high | Pretrains bidirectional encoders by hiding random tokens and predicting them from both sides. |
| T1020 | CTC loss | advanced | high | Trains sequence models when input-output alignment is unknown, as in speech recognition, by summing over all alignments. |

#### Training techniques (37)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1021 | Label smoothing | core | high | Regularizes classifiers by mixing one-hot targets with a uniform distribution to prevent overconfidence. |
| T1022 | Focal loss | advanced | high | Down-weights easy examples in cross-entropy to focus training on hard, misclassified ones under class imbalance. |
| T1023 | InfoNCE contrastive loss | advanced | high | Contrastive loss that trains embeddings to score a matched positive pair above many negatives. |
| T1024 | Contrastive loss (Siamese margin) | core | high | Learns embeddings that pull similar pairs together and push dissimilar pairs beyond a margin. |
| T1025 | Triplet loss | core | high | Learns embeddings where an anchor is closer to a positive than to a negative by a margin. |
| T1026 | Knowledge distillation | core | high | Trains a small student model to match a large teacher's softened output distribution. |
| T1027 | Mixup | core | high | Regularizes by training on convex combinations of pairs of examples and their labels. |
| T1028 | CutMix | advanced | high | Augments images by pasting a patch from one image into another and mixing labels by patch area. |
| T1029 | Cutout (random erasing) | core | high | Augments images by masking a random rectangular region to improve robustness and reduce overfitting. |
| T1030 | Random flip and crop data augmentation | intro | medium | Enlarges training data with label-preserving transformations to improve generalization. |
| T1031 | LoRA | advanced | high | Fine-tunes large models efficiently by learning a low-rank update added to frozen weights. |
| T1032 | Gradient accumulation | core | medium | Simulates a larger batch by summing gradients over several small batches before one update. |
| T1033 | Gradient checkpointing | advanced | high | Saves memory during training by storing only some activations and recomputing the rest in the backward pass. |
| T1034 | Mixed-precision loss scaling | advanced | high | Prevents small half-precision gradients from underflowing by scaling the loss up and gradients back down, adjusting dynamically. |
| T1035 | Teacher forcing | core | high | Trains sequence models by feeding the ground-truth previous token as input instead of the model's own prediction. |
| T1036 | Scheduled sampling | advanced | high | Reduces exposure bias by gradually replacing ground-truth inputs with model predictions during sequence training. |
| T1037 | EMA of model weights (Polyak averaging) | core | high | Keeps a smoothed average of model weights for more stable and better-generalizing evaluation. |
| T1038 | Stochastic weight averaging | advanced | high | Improves generalization by averaging weights from several points along the training trajectory. |
| T1039 | Sharpness-aware minimization | advanced | high | Improves generalization by minimizing the worst-case loss in a small neighborhood around the weights. |
| T1040 | Straight-through estimator | advanced | high | Backpropagates through non-differentiable operations like rounding by treating them as identity in the backward pass. |
| T1041 | Gumbel-softmax | advanced | high | Gives a differentiable approximation to sampling from a categorical distribution. |
| T1042 | Curriculum learning | core | medium | Speeds and improves training by presenting easy examples before hard ones. |
| T1043 | Stochastic depth | advanced | high | Regularizes very deep residual networks by randomly skipping whole residual blocks during training. |
| T1044 | Magnitude pruning | core | high | Compresses networks by removing the weights with the smallest absolute values. |
| T1045 | Lottery ticket hypothesis (iterative pruning with rewinding) | advanced | high | Finds sparse subnetworks that train to full accuracy by pruning and rewinding remaining weights to their initial values. |
| T1046 | Int8 absmax quantization | core | high | Shrinks models by mapping floats to 8-bit integers using a scale from the maximum absolute value. |
| T1047 | Zero-point (asymmetric) quantization | advanced | high | Maps floats to unsigned 8-bit integers with a scale and zero point covering the value range. |
| T1048 | Elastic weight consolidation | advanced | high | Prevents catastrophic forgetting in continual learning by penalizing changes to weights important for earlier tasks. |
| T1049 | Pseudo-labeling (self-training) | core | high | Uses a model's confident predictions on unlabeled data as labels to retrain it, a semi-supervised method. |
| T1050 | Uncertainty sampling (active learning) | core | high | Reduces labeling cost by querying labels for the unlabeled examples the model is least sure about. |
| T1051 | Federated averaging | advanced | high | Trains a shared model across many devices by averaging locally trained weights without sharing raw data. |
| T1052 | DP-SGD | advanced | high | Trains models with differential privacy by clipping per-example gradients and adding calibrated Gaussian noise. |
| T1053 | Fast gradient sign method | core | high | Creates adversarial examples by perturbing inputs in the sign direction of the loss gradient. |
| T1054 | Projected gradient descent attack | advanced | high | Builds strong adversarial examples by repeated signed gradient steps projected into an epsilon ball. |
| T1055 | Spectral normalization | advanced | high | Stabilizes GAN discriminator training by dividing weights by their largest singular value to bound Lipschitz constant. |
| T1056 | DPO loss | advanced | high | Aligns a language model to human preferences from chosen and rejected pairs without a separate reward model. |
| T1057 | Bradley-Terry reward model loss | advanced | high | Trains a reward model so preferred responses score higher than rejected ones under a pairwise probability model. |

#### Generative models (16)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1058 | Autoencoder | core | high | Learns a compressed representation by training a network to reconstruct its input through a bottleneck. |
| T1059 | VAE reparameterization trick | advanced | high | Makes sampling differentiable by writing a normal sample as mean plus standard deviation times fixed noise, enabling VAE training. |
| T1060 | VAE KL divergence term (Gaussian) | advanced | high | Measures divergence of a diagonal normal posterior from a standard normal prior, regularizing a VAE's latent space. |
| T1061 | VQ-VAE codebook quantization | advanced | high | Discretizes encoder outputs to their nearest codebook vectors to learn discrete latent representations. |
| T1062 | GAN minimax loss | advanced | high | Trains a generator against a discriminator so generated samples become indistinguishable from real data. |
| T1063 | Wasserstein GAN | advanced | high | Trains GANs more stably by minimizing an estimate of the Wasserstein distance with a Lipschitz-constrained critic. |
| T1064 | DDPM forward noising | advanced | high | Gradually corrupts data with Gaussian noise under a variance schedule, defining training targets for diffusion models. |
| T1065 | DDPM sampling step | advanced | high | Generates data by iteratively denoising pure noise using a model's noise predictions. |
| T1066 | DDIM sampling | advanced | high | Samples diffusion models deterministically with far fewer steps by a non-Markovian reverse process. |
| T1067 | Classifier-free guidance | advanced | high | Strengthens conditioning in diffusion sampling by extrapolating from unconditional toward conditional predictions. |
| T1068 | Flow matching (rectified flow) | advanced | high | Trains a velocity field that transports noise to data along straight paths, then generates by integrating it. |
| T1069 | Langevin dynamics sampling | advanced | high | Draws samples from a distribution using only its score by gradient steps plus injected noise. |
| T1070 | Normalizing flow (affine coupling layer) | advanced | high | Builds invertible transformations with tractable Jacobians for exact likelihood density modeling. |
| T1071 | Restricted Boltzmann machine (contrastive divergence) | advanced | high | Trains an energy-based generative model of binary data by approximating the likelihood gradient with one Gibbs step. |
| T1072 | Neural style transfer (Gram matrix loss) | advanced | high | Renders an image in another image's artistic style by matching feature correlations while keeping content. |
| T1073 | Markov chain text generation | intro | medium | Generates text that imitates a corpus by sampling each next word from words that followed the previous words. |

#### Decoding llm (14)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1074 | Greedy decoding | core | low | Generates text by always picking the most probable next token. |
| T1075 | Beam search | core | medium | Approximates the most probable output sequence by keeping the top-k partial sequences at each step. |
| T1076 | Temperature sampling | core | medium | Controls the randomness of generated text by dividing logits by a temperature before sampling. |
| T1077 | Top-k sampling | core | medium | Samples the next token only from the k most probable tokens to avoid unlikely tokens. |
| T1078 | Nucleus (top-p) sampling | core | medium | Samples from the smallest set of tokens whose cumulative probability exceeds p, adapting to model confidence. |
| T1079 | Min-p sampling | advanced | medium | Samples from tokens whose probability is at least a fraction of the top token's, adapting truncation to confidence. |
| T1080 | Repetition penalty | core | medium | Reduces repetitive text by penalizing logits of tokens already generated. |
| T1081 | Speculative decoding | advanced | high | Speeds LLM generation by letting a small draft model propose tokens that a large model verifies in parallel, preserving its distribution. |
| T1082 | Best-of-N sampling | core | medium | Improves output quality by sampling N candidates and returning the one a scorer or reward model rates highest. |
| T1083 | Self-consistency (majority vote over samples) | core | medium | Improves reasoning accuracy by sampling multiple solutions and returning the most common final answer. |
| T1084 | Perplexity | core | high | Evaluates language models as the exponentiated average negative log-likelihood per token. |
| T1085 | Byte pair encoding | core | medium | Builds a subword vocabulary for tokenization by repeatedly merging the most frequent adjacent symbol pair. |
| T1086 | WordPiece tokenization | core | medium | Tokenizes words into subwords by greedily matching the longest vocabulary entry, marking continuations with ##. |
| T1087 | Unigram language model tokenization | advanced | high | Segments text into the subword sequence with the highest probability under a unigram model. |

#### Reinforcement learning (28)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1088 | Epsilon-greedy bandit | core | medium | Balances exploration and exploitation by picking a random arm with small probability and the best estimated arm otherwise. |
| T1089 | UCB1 | core | high | Chooses bandit arms by adding a confidence bonus to the average reward, achieving logarithmic regret. |
| T1090 | Thompson sampling (Beta-Bernoulli) | core | high | Picks bandit arms by sampling from each arm's posterior and choosing the arm with the best sample. |
| T1091 | Boltzmann (softmax) exploration | core | medium | Selects actions with probabilities proportional to exponentiated value estimates to balance exploration. |
| T1092 | Gradient bandit algorithm | core | high | Learns action preferences for a bandit by stochastic gradient ascent on expected reward with a baseline. |
| T1093 | EXP3 | advanced | high | Solves adversarial multi-armed bandits by exponential weights with importance-weighted reward estimates. |
| T1094 | LinUCB (contextual bandit) | advanced | high | Chooses actions in contextual bandits using a linear reward model plus an upper confidence bonus. |
| T1095 | Q-learning | core | high | Learns optimal action values off-policy from experience, without a model of the environment. |
| T1096 | SARSA | core | high | Learns action values for the policy being followed by on-policy temporal-difference control. |
| T1097 | Expected SARSA | core | high | TD control that updates toward the expected value of the next state under the policy, reducing variance. |
| T1098 | Double Q-learning | advanced | high | Reduces overestimation bias in Q-learning by using one estimate to pick the next action and another to evaluate it. |
| T1099 | Dyna-Q | advanced | high | Speeds learning by combining direct Q-learning with planning updates from a learned model of the environment. |
| T1100 | Value iteration | core | high | Computes optimal values and policy of a known Markov decision process by repeated Bellman optimality backups. |
| T1101 | Iterative policy evaluation | core | high | Computes the value function of a fixed policy in a known MDP by repeated Bellman expectation backups. |
| T1102 | Policy iteration | core | high | Finds an optimal policy of a known MDP by alternating policy evaluation and greedy policy improvement. |
| T1103 | TD(0) | core | high | Estimates state values under a policy by bootstrapping from the next state's estimate. |
| T1104 | TD(lambda) with eligibility traces | advanced | high | Blends multi-step returns for value prediction using decaying eligibility traces that credit recently visited states. |
| T1105 | Monte Carlo discounted return (reward-to-go) | core | medium | Estimates values from complete episodes using the discounted sum of future rewards. |
| T1106 | REINFORCE | core | high | Optimizes a stochastic policy by ascending return-weighted log-probability gradients from sampled episodes. |
| T1107 | Actor-critic | advanced | high | Learns a policy (actor) using a learned value function (critic) to reduce gradient variance. |
| T1108 | Generalized advantage estimation | advanced | high | Computes low-variance advantage estimates for policy gradients as an exponentially weighted sum of TD errors. |
| T1109 | Experience replay buffer | core | medium | Stabilizes off-policy learning by storing transitions and sampling random minibatches to break correlations. |
| T1110 | Prioritized experience replay | advanced | high | Samples stored transitions in proportion to their TD error so learning focuses on surprising experiences. |
| T1111 | Target network soft update | core | high | Stabilizes value-based learning by bootstrapping from a slowly tracking copy of the network. |
| T1112 | Deep Q-network | advanced | high | Learns action values with a neural network, using replay and a target network, to act from raw observations. |
| T1113 | PPO clipped objective | advanced | high | Stabilizes policy gradient updates by clipping the probability ratio so the new policy stays close to the old one. |
| T1114 | GRPO (group relative policy optimization) | advanced | high | Trains LLM policies with PPO-style updates using group-normalized rewards of sampled responses instead of a value network. |
| T1115 | Behavior cloning | core | high | Learns a policy by supervised learning on expert state-action demonstrations. |

#### Search planning (17)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1116 | Minimax | core | medium | Chooses optimal moves in two-player zero-sum games assuming the opponent also plays optimally. |
| T1117 | Alpha-beta pruning | core | high | Speeds minimax by skipping branches that cannot affect the final decision, giving the same result. |
| T1118 | Negamax | core | medium | Simplifies minimax for zero-sum games by negating scores between players. |
| T1119 | Expectimax | core | medium | Chooses moves in games with chance by maximizing expected utility over random outcomes. |
| T1120 | Monte Carlo tree search (UCT) | advanced | high | Plans in large games by building a search tree from random playouts guided by an upper confidence bound. |
| T1121 | AC-3 (arc consistency) | core | high | Prunes constraint satisfaction domains by removing values without support across each binary constraint. |
| T1122 | Backtracking search with MRV and LCV | core | medium | Solves constraint satisfaction problems by depth-first assignment with heuristics that pick the most constrained variable first. |
| T1123 | Min-conflicts heuristic | core | medium | Solves constraint problems like n-queens by repeatedly reassigning a conflicted variable to the value with fewest conflicts. |
| T1124 | WalkSAT | advanced | high | Finds satisfying assignments for Boolean formulas by randomized local search over variable flips. |
| T1125 | Propositional resolution | advanced | high | Proves propositional entailment by deriving the empty clause from the negated query and knowledge base. |
| T1126 | Forward chaining | core | medium | Derives all facts entailed by Horn-clause rules by repeatedly firing rules whose premises are known. |
| T1127 | Backward chaining | core | medium | Proves a query by recursively seeking rules whose conclusions match it and proving their premises. |
| T1128 | STRIPS forward state-space planning | core | medium | Finds a sequence of actions transforming an initial state into a goal using precondition, add, and delete lists. |
| T1129 | Bayesian network inference by enumeration | core | high | Computes posterior probabilities in a Bayesian network by summing the joint distribution over hidden variables. |
| T1130 | Variable elimination | advanced | high | Performs exact inference in graphical models by summing out variables one at a time from products of factors. |
| T1131 | Likelihood weighting | advanced | high | Approximates posterior probabilities in a Bayesian network by sampling non-evidence variables and weighting by evidence likelihood. |
| T1132 | Regret matching | advanced | high | Learns game strategies whose average converges to an equilibrium by playing in proportion to positive accumulated regret. |

#### Nlp ir (34)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1133 | Bag of words | intro | low | Represents a document as word counts ignoring order, for text classification and retrieval. |
| T1134 | TF-IDF | core | high | Weights words by frequency in a document discounted by how common they are across documents, for relevance ranking. |
| T1135 | BM25 | core | high | Ranks documents for a search query with saturated term frequency and document length normalization. |
| T1136 | Query likelihood model (Dirichlet smoothing) | advanced | high | Ranks documents by the probability that each document's smoothed language model generates the query. |
| T1137 | Inverted index | core | low | Enables fast full-text search by mapping each term to the documents that contain it. |
| T1138 | Cosine similarity | intro | low | Measures similarity of two vectors by the cosine of the angle between them, ignoring magnitude. |
| T1139 | Jaccard similarity | intro | low | Measures similarity of two sets as the size of their intersection over the size of their union. |
| T1140 | Shingling (w-shingles) | core | medium | Represents documents as sets of contiguous word or character sequences for near-duplicate detection. |
| T1141 | MinHash | advanced | high | Estimates Jaccard similarity between sets quickly with compact signatures, used for near-duplicate detection. |
| T1142 | SimHash | advanced | high | Produces similar bit fingerprints for similar documents so near-duplicates differ in few bits. |
| T1143 | Locality-sensitive hashing (random hyperplanes) | advanced | high | Finds approximate nearest neighbors quickly by hashing similar vectors into the same buckets with high probability. |
| T1144 | Product quantization | advanced | high | Compresses vectors into short codes by quantizing subvectors separately, enabling fast approximate nearest neighbor search. |
| T1145 | N-gram language model with Laplace smoothing | core | medium | Estimates next-word probabilities from n-gram counts, adding one to every count so unseen n-grams get nonzero probability. |
| T1146 | Kneser-Ney smoothing | advanced | high | Smooths n-gram language models by discounting counts and backing off to continuation probabilities based on context diversity. |
| T1147 | Good-Turing estimation | advanced | high | Estimates probabilities of unseen and rare events from the frequencies of frequencies. |
| T1148 | Pointwise mutual information | core | high | Measures how much more often two words co-occur than expected by chance, used for collocations and word vectors. |
| T1149 | Norvig spelling corrector | core | medium | Corrects misspelled words by choosing the most frequent known word within a small edit distance. |
| T1150 | Porter stemmer | core | medium | Reduces English words to stems by rule-based suffix stripping for search and text normalization. |
| T1151 | Lesk algorithm | core | high | Disambiguates a word's sense by choosing the dictionary definition with the most word overlap with its context. |
| T1152 | Word2vec skip-gram with negative sampling | advanced | high | Learns word embeddings by training words to predict their context words against randomly sampled negatives. |
| T1153 | CBOW (continuous bag of words) | advanced | high | Learns word embeddings by predicting a center word from the average of its context word vectors. |
| T1154 | GloVe | advanced | high | Learns word embeddings by fitting dot products to the logarithm of global word co-occurrence counts. |
| T1155 | Latent Dirichlet allocation (collapsed Gibbs sampling) | advanced | high | Discovers latent topics in a document collection, each document being a mixture of topics. |
| T1156 | PageRank | core | high | Ranks web pages by importance as the stationary probability of a random surfer following links. |
| T1157 | HITS (hubs and authorities) | advanced | high | Ranks web pages with two mutually reinforcing scores, good hubs point to good authorities. |
| T1158 | TextRank | advanced | high | Ranks sentences or keywords by a PageRank-style score on a similarity graph for extractive summarization. |
| T1159 | Viterbi algorithm | core | high | Finds the most likely hidden state sequence of a hidden Markov model given observations. |
| T1160 | HMM forward algorithm | core | high | Computes the probability of an observation sequence under a hidden Markov model by summing over all state paths. |
| T1161 | Baum-Welch (forward-backward) | advanced | high | Learns hidden Markov model parameters from unlabeled sequences by expectation-maximization using forward and backward probabilities. |
| T1162 | Maximal marginal relevance | advanced | medium | Selects results that are relevant to a query but not redundant with results already chosen. |
| T1163 | Reciprocal rank fusion | core | medium | Combines several ranked result lists into one ranking by summing reciprocal ranks. |
| T1164 | Rocchio relevance feedback | core | high | Improves a search query by moving its vector toward relevant documents and away from non-relevant ones. |
| T1165 | RankNet pairwise loss | advanced | high | Learns a ranking function from pairwise preferences between documents using a logistic pairwise loss. |
| T1166 | Retrieval-augmented generation | core | high | Grounds a language model's answer by retrieving relevant documents and adding them to its prompt. |

#### Recommender systems (10)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1167 | User-based collaborative filtering | core | medium | Predicts a user's rating of an item from ratings given by similar users. |
| T1168 | Item-based collaborative filtering | core | medium | Predicts ratings or recommends items from similarities between items computed over user ratings. |
| T1169 | Matrix factorization by SGD (Funk SVD) | core | high | Predicts missing ratings by learning low-dimensional latent factors for users and items. |
| T1170 | Alternating least squares (ALS) | advanced | high | Factorizes a rating matrix by alternately solving regularized least squares for user factors and item factors. |
| T1171 | Bayesian personalized ranking (BPR) | advanced | high | Learns item rankings from implicit feedback by preferring observed items over unobserved ones pairwise. |
| T1172 | Popularity baseline recommender | intro | low | Recommends the globally most popular items, a non-personalized baseline that also handles cold-start users. |
| T1173 | Baseline predictor (global mean plus biases) | core | medium | Predicts ratings as the global mean plus learned user and item offsets, a strong recommender baseline. |
| T1174 | Slope One | core | medium | Predicts ratings from average rating differences between pairs of items. |
| T1175 | Content-based filtering | core | medium | Recommends items whose features are similar to those of items the user liked. |
| T1176 | Factorization machines | advanced | high | Models all pairwise feature interactions with factorized weights, effective for sparse data like click prediction. |

#### Evaluation metrics (31)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1177 | Precision, recall, and F1 score | core | medium | Measures classifier quality by the correctness of positive predictions, coverage of true positives, and their harmonic mean. |
| T1178 | Macro and micro averaging | core | medium | Aggregates per-class metrics either equally across classes or by pooling all decisions for multiclass evaluation. |
| T1179 | Confusion matrix | intro | low | Summarizes classifier performance as counts of each true class versus each predicted class. |
| T1180 | Balanced accuracy | core | medium | Measures accuracy on imbalanced data as the average of per-class recall. |
| T1181 | Top-k accuracy | core | low | Counts a prediction as correct if the true class is among the k highest-scored classes. |
| T1182 | ROC AUC | core | high | Measures how well scores rank positives above negatives across all thresholds. |
| T1183 | Average precision (PR AUC) | core | high | Summarizes the precision-recall curve as mean precision at each correctly retrieved positive. |
| T1184 | Log loss | core | medium | Evaluates probabilistic predictions by average negative log-likelihood, heavily penalizing confident errors. |
| T1185 | Brier score | core | medium | Evaluates probabilistic forecasts by mean squared difference between predicted probabilities and outcomes. |
| T1186 | Expected calibration error | advanced | high | Measures how far a model's confidence differs from its actual accuracy, averaged over confidence bins. |
| T1187 | Coefficient of determination (R^2) | core | medium | Measures the fraction of target variance explained by a regression model. |
| T1188 | MAE and RMSE | intro | low | Measures regression error as average absolute error and as square root of average squared error. |
| T1189 | Mean absolute percentage error | core | low | Measures forecast error as the average absolute error relative to actual values, in percent. |
| T1190 | Matthews correlation coefficient | core | high | A balanced binary classification measure that stays informative under class imbalance. |
| T1191 | Cohen's kappa | core | high | Measures agreement between two raters corrected for agreement expected by chance. |
| T1192 | BLEU | core | high | Evaluates machine translation by n-gram precision against reference translations with a brevity penalty. |
| T1193 | ROUGE-L | core | high | Evaluates generated summaries by longest common subsequence overlap with reference summaries. |
| T1194 | Word error rate | core | high | Evaluates speech recognition by word-level edit distance between hypothesis and reference over reference length. |
| T1195 | Precision at k | core | low | Measures the fraction of the top k retrieved items that are relevant. |
| T1196 | Recall at k (hit rate) | core | low | Measures the fraction of relevant items, or of queries with a hit, found in the top k results. |
| T1197 | Mean reciprocal rank | core | medium | Evaluates ranked results by the average inverse position of the first relevant result. |
| T1198 | Mean average precision (mAP) | core | high | Evaluates ranking or detection by averaging average precision across queries or classes. |
| T1199 | NDCG | core | high | Evaluates rankings with graded relevance, discounting gains by position and normalizing by the ideal ranking. |
| T1200 | Intersection over union | core | medium | Measures overlap between a predicted and a ground-truth bounding box or mask. |
| T1201 | Dice coefficient | core | medium | Measures overlap of two segmentation masks as twice the intersection over the total size. |
| T1202 | Non-maximum suppression | core | medium | Removes duplicate object detections by keeping the highest-scoring box among heavily overlapping boxes. |
| T1203 | Adjusted Rand index | advanced | high | Measures agreement between two clusterings corrected for chance. |
| T1204 | Normalized mutual information (clustering) | advanced | high | Measures shared information between two clusterings, normalized to lie between 0 and 1. |
| T1205 | Pass@k (unbiased estimator) | advanced | high | Estimates the probability that at least one of k sampled programs passes the tests, from n samples with c correct. |
| T1206 | Frechet inception distance | advanced | high | Evaluates generative image models by the distance between Gaussian fits of real and generated feature statistics. |
| T1207 | Inception score | advanced | high | Evaluates generated images by the confidence and diversity of a classifier's predictions on them. |

</details>

<details>
<summary><b>Statistics and numerical methods</b> (200)</summary>

#### Descriptive streaming (20)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1208 | Welford's online variance algorithm | core | medium | Computes a running mean and variance in one pass without catastrophic cancellation. |
| T1209 | Exponential moving average | intro | medium | Smooths a series by weighting recent values more, with weights decaying geometrically. |
| T1210 | Simple moving average | intro | low | Smooths a series by averaging the last k values to reveal trends. |
| T1211 | Running median with two heaps | core | low | Maintains the median of a data stream with O(log n) work per insertion. |
| T1212 | Z-score outlier detection | intro | medium | Flags values far from the mean, measured in standard deviations, as outliers. |
| T1213 | Tukey's fences | intro | medium | Flags outliers lying more than 1.5 interquartile ranges below the first or above the third quartile. |
| T1214 | Median absolute deviation | core | medium | Robust measure of spread that is insensitive to outliers, used for robust outlier detection. |
| T1215 | Pearson correlation coefficient | core | medium | Measures the strength and direction of linear association between two variables on a -1 to 1 scale. |
| T1216 | Spearman rank correlation | core | medium | Measures monotonic association by correlating the ranks of two variables. |
| T1217 | Kernel density estimation | core | medium | Estimates a smooth probability density from samples by summing a kernel bump centered on each point. |
| T1218 | Quantile by linear interpolation | intro | low | Computes a percentile that falls between data points by interpolating between neighboring sorted values. |
| T1219 | Skewness and kurtosis | core | medium | Measures the asymmetry and tail heaviness of a distribution. |
| T1220 | Kendall rank correlation | core | medium | Measures ordinal association as the difference between concordant and discordant pairs. |
| T1221 | Trimmed mean | intro | low | Robust average that discards a fixed fraction of the smallest and largest values. |
| T1222 | Winsorizing | core | medium | Limits extreme values by clamping them to chosen percentiles to reduce the effect of outliers. |
| T1223 | Freedman-Diaconis rule | core | medium | Chooses histogram bin width from the interquartile range and sample size. |
| T1224 | CUSUM | advanced | high | Detects a small persistent shift in the mean of a process by accumulating deviations beyond a slack value. |
| T1225 | Mahalanobis distance | core | medium | Measures how far a point is from a distribution's center accounting for correlations, used for multivariate outlier detection. |
| T1226 | Bessel's correction | intro | medium | Divides by n - 1 instead of n so the sample variance is an unbiased estimate of the population variance. |
| T1227 | Shewhart control chart | core | high | Monitors a process for out-of-control behavior by flagging points beyond three-sigma control limits. |

#### Sampling monte carlo (29)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1228 | Fisher-Yates shuffle | intro | low | Produces a uniformly random permutation of a list in linear time. |
| T1229 | Reservoir sampling (Algorithm R) | core | medium | Selects k items uniformly at random from a stream of unknown length in one pass. |
| T1230 | Weighted reservoir sampling (A-Res) | advanced | medium | Samples k items from a stream with probability proportional to their weights. |
| T1231 | Box-Muller transform | core | high | Generates standard normal random numbers from pairs of uniform random numbers. |
| T1232 | Marsaglia polar method | core | high | Generates normal random numbers from uniform points inside the unit circle without trig functions. |
| T1233 | Inverse transform sampling | core | medium | Samples from a distribution by applying its inverse cumulative distribution function to uniform random numbers. |
| T1234 | Rejection sampling | core | medium | Draws samples from a hard target density by proposing from an easy one and accepting with a density ratio. |
| T1235 | Alias method | advanced | high | Samples from a discrete distribution in constant time after linear-time table setup. |
| T1236 | Monte Carlo estimation of pi | intro | low | Estimates pi from the fraction of random points in a square that fall inside the inscribed quarter circle. |
| T1237 | Monte Carlo integration | core | medium | Approximates an integral by averaging the function at random points and multiplying by the domain size. |
| T1238 | Importance sampling | advanced | high | Reduces Monte Carlo variance by sampling from a proposal concentrated where the integrand matters and reweighting. |
| T1239 | Metropolis-Hastings algorithm | advanced | high | Generates samples from an unnormalized probability distribution via a Markov chain with accept-reject moves. |
| T1240 | Gibbs sampling | advanced | high | Samples a joint distribution by repeatedly drawing each variable from its conditional given the others. |
| T1241 | Hamiltonian Monte Carlo | advanced | high | MCMC method that uses gradient-driven simulated dynamics to make distant, high-acceptance proposals. |
| T1242 | Stratified sampling | core | medium | Reduces variance by dividing the population or domain into strata and sampling each separately. |
| T1243 | Latin hypercube sampling | advanced | medium | Spreads samples so each dimension's range is covered evenly, giving better coverage in experiments and simulations. |
| T1244 | Gambler's ruin simulation | intro | medium | Simulates a random walk with absorbing barriers to estimate the probability of going broke. |
| T1245 | Sattolo's algorithm | core | high | Generates a random cyclic permutation consisting of one single cycle. |
| T1246 | Floyd's random sampling algorithm | advanced | medium | Selects a uniformly random k-subset of 1..n using exactly k random draws. |
| T1247 | Selection sampling (Algorithm S) | core | medium | Selects k of N records in order with equal probability in one sequential pass. |
| T1248 | Buffon's needle | intro | high | Estimates pi from how often randomly dropped needles cross parallel lines. |
| T1249 | Ziggurat algorithm | advanced | high | Fast rejection sampler for normal or exponential variates using stacked rectangles. |
| T1250 | Antithetic variates | advanced | high | Reduces Monte Carlo variance by pairing each random draw u with 1 - u. |
| T1251 | Control variates | advanced | high | Reduces Monte Carlo variance by subtracting a correlated quantity with known mean. |
| T1252 | Knuth's Poisson sampling algorithm | core | high | Draws Poisson-distributed counts by multiplying uniforms until the product falls below e^-lambda. |
| T1253 | Birthday problem simulation | intro | medium | Shows the surprisingly high chance that two people in a small group share a birthday. |
| T1254 | Monty Hall simulation | intro | medium | Demonstrates that switching doors wins two thirds of the time in the game show puzzle. |
| T1255 | Coupon collector simulation | intro | medium | Estimates how many random draws are needed to collect all n distinct types, about n ln n. |
| T1256 | Correlated Gaussian sampling via Cholesky | core | high | Generates correlated normal vectors by multiplying independent normals by a Cholesky factor of the covariance. |

#### Inference testing (33)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1257 | Bootstrap confidence interval | core | high | Estimates the uncertainty of a statistic by recomputing it on many resamples drawn with replacement. |
| T1258 | Permutation test | core | high | Tests whether two groups differ by comparing the observed difference to differences under random relabeling. |
| T1259 | Student's t-test | core | high | Tests whether two group means differ significantly, assuming equal variances. |
| T1260 | Welch's t-test | core | high | Tests whether two means differ without assuming equal variances. |
| T1261 | Chi-square test | core | high | Tests whether observed category counts differ from expected counts or whether two categorical variables are independent. |
| T1262 | Fisher's exact test | advanced | high | Computes an exact p-value for association in a 2x2 table with small counts. |
| T1263 | Mann-Whitney U test | core | high | Nonparametric test of whether one group tends to have larger values than another. |
| T1264 | Kolmogorov-Smirnov test | core | high | Tests whether a sample follows a reference distribution, or two samples share one, using the largest CDF gap. |
| T1265 | Bonferroni correction | core | high | Controls the family-wise error rate when running many tests by dividing the significance level by the number of tests. |
| T1266 | Benjamini-Hochberg procedure | advanced | high | Controls the false discovery rate across many hypothesis tests. |
| T1267 | Wilson score interval | core | high | Gives a confidence interval for a proportion that behaves well for small samples, also used to rank items by ratings. |
| T1268 | Beta-Binomial Bayesian update | core | high | Updates a Beta prior belief about a success probability with observed successes and failures. |
| T1269 | Kaplan-Meier estimator | advanced | high | Estimates a survival curve from time-to-event data with censored observations. |
| T1270 | A/B test sample size (power analysis) | core | high | Computes how many users per group an A/B test needs to detect a given effect with the desired power. |
| T1271 | Sequential probability ratio test | advanced | high | Tests hypotheses on data as it arrives, stopping as soon as the evidence crosses a threshold. |
| T1272 | Two-proportion z-test | core | high | Tests whether two conversion rates differ significantly, common in A/B testing. |
| T1273 | Paired t-test | core | high | Tests whether the mean difference between paired measurements is zero. |
| T1274 | One-way ANOVA | core | high | Tests whether the means of three or more groups are all equal. |
| T1275 | Wilcoxon signed-rank test | core | high | Nonparametric test of whether paired differences are centered at zero. |
| T1276 | Kruskal-Wallis H test | advanced | high | Nonparametric test of whether several groups come from the same distribution. |
| T1277 | Holm-Bonferroni method | advanced | high | Controls the family-wise error rate with more power than plain Bonferroni by testing sorted p-values step down. |
| T1278 | McNemar's test | core | high | Tests whether paired binary outcomes changed, for example the same subjects before and after. |
| T1279 | Sign test | intro | high | Nonparametric test of whether the median difference between pairs is zero, using only signs. |
| T1280 | Wald-Wolfowitz runs test | core | high | Tests whether a binary sequence is random by comparing its number of runs with the expected number. |
| T1281 | Grubbs' test | core | high | Detects a single outlier in normally distributed data. |
| T1282 | Cohen's d | intro | medium | Measures effect size as the difference in means in units of pooled standard deviation. |
| T1283 | Benford's law test | core | high | Checks whether leading digits follow the log10(1 + 1/d) distribution, used for fraud detection. |
| T1284 | Bayes' theorem | intro | high | Computes the probability of a hypothesis given evidence from a prior and likelihoods, for example disease given a positive test. |
| T1285 | Laplace's rule of succession | core | medium | Estimates the probability of the next success as (s + 1)/(n + 2) to avoid zero estimates. |
| T1286 | Log-rank test | advanced | high | Compares the survival curves of two groups to test whether their event rates differ. |
| T1287 | Likelihood ratio test | advanced | high | Compares nested models by twice the log-likelihood difference, referred to a chi-square distribution. |
| T1288 | Wald interval | intro | medium | Gives a simple confidence interval for a proportion as p plus or minus z times sqrt(p(1-p)/n). |
| T1289 | Jackknife resampling | core | high | Estimates the bias and standard error of a statistic by recomputing it with each observation left out. |

#### Estimation filtering (13)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1290 | Kalman filter (1D) | core | high | Optimally estimates a hidden state from noisy measurements by blending predictions and observations by their uncertainties. |
| T1291 | Alpha-beta filter | core | high | Tracks position and velocity from noisy measurements using two fixed correction gains. |
| T1292 | Particle filter | advanced | high | Estimates a hidden state in nonlinear noisy systems by propagating, weighting, and resampling many random hypotheses. |
| T1293 | Complementary filter | core | high | Fuses gyroscope and accelerometer data by high-passing one and low-passing the other to estimate orientation. |
| T1294 | RANSAC | advanced | high | Robustly fits a model to data containing many outliers by keeping the hypothesis with the most inliers. |
| T1295 | Maximum likelihood estimation (grid search) | core | medium | Estimates a parameter by choosing the value that makes the observed data most probable. |
| T1296 | Extended Kalman filter | advanced | high | Applies the Kalman filter to nonlinear systems by linearizing the dynamics and measurement with Jacobians. |
| T1297 | Holt's linear trend method | core | high | Forecasts a series with a trend by exponentially smoothing both a level and a slope. |
| T1298 | Theil-Sen estimator | advanced | medium | Robust line fit that uses the median of all pairwise slopes, resisting outliers. |
| T1299 | Recursive least squares | advanced | high | Updates least squares parameter estimates one sample at a time, used in adaptive filtering. |
| T1300 | Yule-Walker autoregressive fit | advanced | high | Estimates autoregressive time-series coefficients from autocorrelations. |
| T1301 | Hampel filter | core | medium | Detects and replaces outliers in a series using a moving median and median absolute deviation. |
| T1302 | Method of moments | core | medium | Estimates distribution parameters by equating sample moments to theoretical moments. |

#### Root finding optimization (12)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1303 | Bisection method | intro | medium | Finds a root of a continuous function by repeatedly halving an interval where the sign changes. |
| T1304 | Newton-Raphson method | core | medium | Finds roots quickly by following tangent lines, with quadratic convergence near the root. |
| T1305 | Secant method | core | medium | Finds roots like Newton's method but approximates the derivative from the last two points. |
| T1306 | False position method | core | medium | Finds a root by keeping a sign-change bracket and choosing the next point by linear interpolation. |
| T1307 | Fixed-point iteration | core | medium | Solves x = g(x) by repeatedly applying g, converging when g is a contraction. |
| T1308 | Babylonian square root method | intro | medium | Computes square roots by averaging a guess with the number divided by the guess. |
| T1309 | Golden-section search | core | high | Finds the minimum of a unimodal function by shrinking a bracket using golden ratio proportions. |
| T1310 | Brent's method | advanced | medium | Robust root finder combining bisection, secant, and inverse quadratic interpolation for guaranteed fast convergence. |
| T1311 | Halley's method | advanced | medium | Root finder using first and second derivatives with cubic convergence. |
| T1312 | Muller's method | advanced | medium | Root finder that fits a parabola through three points and can find complex roots. |
| T1313 | Durand-Kerner method | advanced | high | Finds all roots of a polynomial at once by simultaneous iteration in the complex plane. |
| T1314 | Aitken's delta-squared process | advanced | high | Accelerates the convergence of a slowly converging sequence. |

#### Interpolation integration (18)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1315 | Lagrange interpolation | core | medium | Finds the unique polynomial passing through given points to estimate values between them. |
| T1316 | Newton's divided differences | core | medium | Builds the interpolating polynomial incrementally from a table of divided differences. |
| T1317 | Linear interpolation table lookup | intro | low | Estimates values between tabulated points by drawing straight lines between neighbors. |
| T1318 | Cubic spline interpolation | advanced | medium | Fits a smooth piecewise cubic curve through points with continuous first and second derivatives. |
| T1319 | Horner's method | intro | medium | Evaluates a polynomial efficiently with n multiplications and additions by nesting. |
| T1320 | Trapezoidal rule | intro | medium | Approximates a definite integral by summing trapezoids under the curve. |
| T1321 | Simpson's rule | intro | medium | Approximates a definite integral by fitting parabolas over pairs of intervals. |
| T1322 | Romberg integration | advanced | high | Accurately computes integrals by extrapolating trapezoidal estimates with halving step sizes. |
| T1323 | Gaussian quadrature | advanced | high | Integrates functions with high accuracy using optimally placed nodes and weights. |
| T1324 | Finite difference derivative | intro | medium | Approximates a derivative from function values at nearby points. |
| T1325 | Richardson extrapolation | advanced | high | Improves an approximation by combining results at two step sizes to cancel the leading error term. |
| T1326 | Neville's algorithm | advanced | medium | Evaluates the interpolating polynomial at a point recursively without computing its coefficients. |
| T1327 | Chebyshev nodes | advanced | high | Chooses interpolation points clustered at the interval ends to avoid wild oscillation of high-degree polynomials. |
| T1328 | Midpoint rule | intro | medium | Approximates an integral by summing rectangles whose heights are the function at interval midpoints. |
| T1329 | Adaptive Simpson's method | advanced | high | Integrates accurately by recursively subdividing only where the error estimate is large. |
| T1330 | Inverse distance weighting | core | medium | Interpolates scattered data by averaging known values weighted by inverse distance. |
| T1331 | Forward-mode automatic differentiation (dual numbers) | advanced | high | Computes exact derivatives alongside function values by propagating derivative parts through arithmetic. |
| T1332 | Complex-step derivative | advanced | high | Computes derivatives to machine precision by evaluating the function at a tiny imaginary step. |

#### Ode solvers (12)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1333 | Euler method | intro | medium | Numerically solves differential equations by stepping along the current slope. |
| T1334 | Heun's method | core | high | Solves ODEs more accurately than Euler's method by averaging the slopes at the start and predicted end of a step. |
| T1335 | Runge-Kutta 4 (RK4) | core | high | Solves ODEs with fourth-order accuracy by combining four slope estimates per step. |
| T1336 | Velocity Verlet integration | core | high | Integrates Newton's equations of motion with good long-term energy conservation, used in molecular dynamics and games. |
| T1337 | Leapfrog integration | core | high | Integrates motion by staggering position and velocity updates by half steps, preserving energy over long runs. |
| T1338 | Symplectic Euler | core | high | Updates velocity first then position with the new velocity, keeping orbits and oscillations stable. |
| T1339 | Midpoint method (RK2) | core | high | Second-order ODE solver that uses the slope at the middle of each step. |
| T1340 | Backward Euler method | core | high | Implicit ODE solver that is stable for stiff equations because it solves for the next state. |
| T1341 | Adams-Bashforth method | advanced | high | Multistep ODE solver that reuses previous slopes to advance with one new function evaluation per step. |
| T1342 | Adaptive step size Runge-Kutta (RKF45) | advanced | high | Solves ODEs with automatic step size control by comparing two embedded solutions of different order. |
| T1343 | Shooting method | advanced | high | Solves boundary value problems by adjusting the initial slope until the solution hits the far boundary. |
| T1344 | FTCS scheme for the heat equation | advanced | high | Simulates heat diffusion along a rod by explicit finite differences in time and space. |

#### Linear algebra (22)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1345 | Gaussian elimination with partial pivoting | core | medium | Solves a system of linear equations by reducing the matrix to triangular form with row swaps for stability. |
| T1346 | Gauss-Jordan elimination (matrix inverse) | core | medium | Computes a matrix inverse or solves systems by reducing an augmented matrix to the identity. |
| T1347 | LU decomposition | core | medium | Factors a matrix into lower and upper triangular parts to solve many systems with the same matrix quickly. |
| T1348 | Cholesky decomposition | core | medium | Factors a symmetric positive-definite matrix as L times L transpose for efficient solving and sampling. |
| T1349 | Gram-Schmidt QR decomposition | core | medium | Turns a set of vectors into an orthonormal basis, giving a QR factorization of a matrix. |
| T1350 | Power iteration | core | high | Finds the dominant eigenvalue and eigenvector of a matrix by repeated multiplication. |
| T1351 | Inverse iteration | advanced | high | Finds the eigenvector for the eigenvalue closest to a chosen shift. |
| T1352 | QR algorithm | advanced | high | Computes all eigenvalues of a matrix by repeatedly factoring it and multiplying the factors in reverse order. |
| T1353 | Jacobi iterative method | core | medium | Iteratively solves a diagonally dominant linear system by updating every unknown from the previous iterate. |
| T1354 | Gauss-Seidel method | core | medium | Iteratively solves a linear system using freshly updated values within each sweep for faster convergence. |
| T1355 | Successive over-relaxation | advanced | medium | Accelerates Gauss-Seidel iteration by over-relaxing each update with a factor between 1 and 2. |
| T1356 | Conjugate gradient method | advanced | high | Solves symmetric positive-definite linear systems iteratively in at most n steps using conjugate search directions. |
| T1357 | Strassen's algorithm | advanced | medium | Multiplies matrices with seven instead of eight block products, giving about O(n^2.81) time. |
| T1358 | Cramer's rule | intro | medium | Solves a small linear system by ratios of determinants. |
| T1359 | Householder reflection | advanced | high | Zeroes entries below the diagonal using reflections to compute stable QR factorizations. |
| T1360 | Thomas algorithm | core | medium | Solves tridiagonal linear systems in linear time. |
| T1361 | Laplace cofactor expansion | intro | medium | Computes a determinant recursively by expanding along a row into signed minors. |
| T1362 | Rayleigh quotient iteration | advanced | high | Finds an eigenpair with cubic convergence by updating the shift with the Rayleigh quotient. |
| T1363 | Givens rotation | advanced | high | Zeroes one matrix entry at a time with a plane rotation, used in QR factorization. |
| T1364 | Jacobi eigenvalue algorithm | advanced | high | Finds all eigenvalues of a symmetric matrix by repeatedly rotating away the largest off-diagonal entry. |
| T1365 | Sherman-Morrison formula | advanced | high | Updates a matrix inverse cheaply after a rank-one change. |
| T1366 | Freivalds' algorithm | advanced | high | Probabilistically verifies a matrix product C = AB in O(n^2) time using random vectors. |

#### Floating point (11)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1367 | Kahan summation | core | high | Adds many floating point numbers while tracking lost low-order bits to reduce rounding error. |
| T1368 | Pairwise summation | core | high | Sums floating point numbers recursively in halves so rounding error grows only logarithmically. |
| T1369 | Fast inverse square root | advanced | high | Approximates 1/sqrt(x) quickly via a bit-level trick for normalizing vectors in 3D graphics. |
| T1370 | Machine epsilon by halving loop | intro | medium | Finds the smallest number that changes 1.0 when added, revealing floating point precision. |
| T1371 | IEEE 754 float decomposition | core | medium | Splits a floating point number into sign, exponent, and mantissa as stored in IEEE 754 format. |
| T1372 | Banker's rounding | intro | medium | Rounds ties to the nearest even digit so rounding errors do not accumulate in one direction. |
| T1373 | TwoSum error-free transformation | advanced | high | Computes a floating point sum and its exact rounding error so the two add up exactly. |
| T1374 | Numerically stable quadratic formula | core | high | Computes quadratic roots avoiding catastrophic cancellation when b^2 is much larger than 4ac. |
| T1375 | Fixed-point arithmetic | core | medium | Represents fractions as scaled integers for fast deterministic math on hardware without floating point. |
| T1376 | Stochastic rounding | advanced | high | Rounds up or down randomly in proportion to distance so rounding errors average out, used in low-precision training. |
| T1377 | CORDIC | advanced | high | Computes sine, cosine, and other functions using only shifts, adds, and a small angle table, as in calculators and FPGAs. |

#### Signal processing (30)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1378 | Discrete Fourier transform | core | high | Decomposes a sampled signal into its frequency components. |
| T1379 | Cooley-Tukey FFT | core | high | Computes the discrete Fourier transform in O(n log n) by recursively splitting even and odd samples. |
| T1380 | Inverse FFT | core | high | Reconstructs a time-domain signal from its frequency components. |
| T1381 | FIR filter | core | medium | Filters a signal by a weighted sum of recent input samples, for example to remove high frequencies. |
| T1382 | First-order IIR low-pass filter | core | medium | Removes high-frequency noise by blending each new sample with the previous output. |
| T1383 | First-order high-pass filter | core | high | Removes slow drift and DC offset while keeping fast changes in a signal. |
| T1384 | Median filter (1D) | intro | medium | Removes spike noise from a signal while preserving edges by replacing each sample with its neighborhood median. |
| T1385 | Goertzel algorithm | advanced | high | Efficiently measures the strength of one frequency in a signal, as in DTMF tone detection. |
| T1386 | Autocorrelation pitch detection | core | high | Estimates the fundamental frequency of a periodic signal from the lag where it best matches itself. |
| T1387 | Zero-crossing rate | intro | medium | Measures how often a signal changes sign, used to estimate frequency or distinguish noisy from voiced audio. |
| T1388 | Dynamic time warping | core | high | Measures the similarity of two sequences that may vary in speed by finding the best nonlinear alignment. |
| T1389 | Hann window | core | high | Tapers a signal segment to zero at the ends to reduce spectral leakage before a Fourier transform. |
| T1390 | Decimation (downsampling) | core | medium | Reduces the sample rate by low-pass filtering and then keeping every Mth sample to avoid aliasing. |
| T1391 | Fast convolution via FFT | advanced | high | Convolves long signals quickly by multiplying their Fourier transforms. |
| T1392 | Envelope follower | core | high | Tracks the amplitude envelope of an audio signal with fast attack and slow release. |
| T1393 | Savitzky-Golay filter | advanced | high | Smooths data by fitting low-degree polynomials in a sliding window, preserving peak shapes. |
| T1394 | Discrete cosine transform | core | high | Expresses a signal as a sum of cosines, concentrating energy in a few coefficients for JPEG and MP3 compression. |
| T1395 | Walsh-Hadamard transform | advanced | high | Transforms a signal into Walsh basis functions using only additions and subtractions. |
| T1396 | Haar wavelet transform | core | high | Decomposes a signal into averages and details at multiple scales for compression and denoising. |
| T1397 | Biquad filter | advanced | high | Second-order recursive filter used to implement low-pass, high-pass, band-pass, and EQ filters in audio. |
| T1398 | Windowed-sinc filter design | advanced | high | Designs a low-pass FIR filter by truncating the ideal sinc response and applying a window. |
| T1399 | Levinson-Durbin recursion | advanced | high | Efficiently solves Toeplitz systems to compute linear prediction coefficients for speech coding. |
| T1400 | Overlap-add method | advanced | high | Filters a long signal by convolving blocks separately and summing their overlapping tails. |
| T1401 | Short-time Fourier transform | core | high | Shows how the frequency content of a signal changes over time. |
| T1402 | Mu-law companding | core | high | Compresses audio dynamic range so quiet sounds keep resolution in 8-bit telephone audio. |
| T1403 | Karplus-Strong string synthesis | advanced | high | Synthesizes plucked string sounds by feeding noise through a delay line with averaging. |
| T1404 | Schmitt trigger | core | high | Converts a noisy signal into clean on/off states using separate high and low thresholds. |
| T1405 | Cross-correlation time delay estimation | core | high | Estimates the delay between two signals by finding the lag of maximum cross-correlation. |
| T1406 | Delta-sigma modulation | advanced | high | Converts a signal to a high-rate 1-bit stream whose average tracks the input, as in ADCs and DACs. |
| T1407 | Whittaker-Shannon interpolation | advanced | high | Reconstructs a continuous band-limited signal from its samples using sinc functions. |

</details>

<details>
<summary><b>Graphics, vision and games</b> (149)</summary>

#### Image processing (46)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1408 | Grayscale conversion (Rec. 601 luma) | intro | medium | Converts color to gray using weights that match human sensitivity to green, red, and blue. |
| T1409 | Sobel operator | core | high | Detects edges by estimating the image intensity gradient with 3x3 kernels. |
| T1410 | Prewitt operator | core | high | Detects edges by approximating image gradients with uniform-weight 3x3 kernels. |
| T1411 | Laplacian filter | core | high | Highlights regions of rapid intensity change by approximating the second derivative, used for edges and sharpening. |
| T1412 | Canny edge detector | advanced | high | Finds thin, connected edges using smoothing, gradients, non-maximum suppression, and hysteresis thresholds. |
| T1413 | Gaussian blur | core | medium | Smooths an image and reduces noise by convolving with a Gaussian kernel. |
| T1414 | Box blur | intro | low | Blurs an image by replacing each pixel with the average of its neighborhood. |
| T1415 | Median filter (image) | core | medium | Removes salt-and-pepper noise from images while preserving edges. |
| T1416 | Unsharp masking | core | medium | Sharpens an image by adding back the difference between the image and a blurred copy. |
| T1417 | Histogram equalization | core | high | Improves image contrast by remapping intensities so their cumulative distribution becomes uniform. |
| T1418 | Otsu's method | core | high | Automatically picks a threshold to separate foreground from background by maximizing between-class variance. |
| T1419 | Floyd-Steinberg dithering | core | high | Reduces color depth while preserving apparent shading by diffusing quantization error to neighboring pixels. |
| T1420 | Ordered dithering | core | high | Approximates shades with limited colors by thresholding against a repeating Bayer threshold matrix. |
| T1421 | Nearest-neighbor scaling | intro | low | Resizes an image by copying the closest source pixel, keeping hard pixel edges. |
| T1422 | Bilinear interpolation | core | medium | Resamples images smoothly by blending the four nearest pixels by distance. |
| T1423 | Bicubic interpolation | advanced | medium | Resizes images with smoother results by fitting cubic curves through a 4x4 pixel neighborhood. |
| T1424 | Connected-component labeling | core | medium | Labels separate regions of connected foreground pixels so objects can be counted and measured. |
| T1425 | Erosion and dilation | core | medium | Shrinks or grows foreground shapes in binary images to remove noise or fill gaps. |
| T1426 | Morphological opening and closing | core | medium | Removes small specks (opening) or fills small holes (closing) by combining erosion and dilation. |
| T1427 | Hough transform | advanced | high | Detects straight lines in an image by voting in a parameter space of angle and distance. |
| T1428 | Seam carving | advanced | high | Resizes images by removing low-energy paths of pixels so important content is preserved. |
| T1429 | Alpha compositing (Porter-Duff over) | core | medium | Combines a partially transparent foreground layer with a background. |
| T1430 | Gamma correction | intro | medium | Adjusts pixel values to match the nonlinear way displays and human vision perceive brightness. |
| T1431 | RGB to HSV conversion | intro | medium | Converts colors to hue, saturation, and value, a model matching how people describe color. |
| T1432 | YCbCr chroma subsampling | core | high | Separates brightness from color and stores color at lower resolution since eyes are less sensitive to it, as in JPEG. |
| T1433 | Median cut color quantization | advanced | high | Reduces an image to a small palette by recursively splitting color boxes along their widest channel. |
| T1434 | Template matching (normalized cross-correlation) | core | medium | Finds where a small pattern image best matches inside a larger image. |
| T1435 | Harris corner detector | advanced | high | Detects corner points where image intensity changes strongly in two directions. |
| T1436 | Roberts cross | core | high | Early edge detector using 2x2 diagonal difference kernels. |
| T1437 | Bilateral filter | advanced | high | Smooths images while preserving edges by weighting neighbors by both distance and intensity similarity. |
| T1438 | Kuwahara filter | advanced | high | Edge-preserving smoothing that produces a painterly look by picking the least-varying quadrant mean. |
| T1439 | Atkinson dithering | core | high | Error-diffusion dithering from the early Macintosh that spreads only part of the error for higher contrast. |
| T1440 | Contrast stretching | intro | low | Expands the intensity range of an image to use the full 0 to 255 scale. |
| T1441 | Histogram matching | advanced | high | Remaps an image's intensities so its histogram matches a reference image's histogram. |
| T1442 | Distance transform | core | medium | Computes for each pixel the distance to the nearest background pixel, used in shape analysis and skeletons. |
| T1443 | Zhang-Suen thinning | advanced | high | Reduces binary shapes to one-pixel-wide skeletons while preserving connectivity. |
| T1444 | Difference of Gaussians | core | high | Enhances edges and detects blobs by subtracting two Gaussian-blurred copies at different scales. |
| T1445 | Gaussian pyramid | core | medium | Builds a multi-scale image stack by repeatedly blurring and halving resolution. |
| T1446 | Lucas-Kanade optical flow | advanced | high | Estimates motion between two video frames by solving for the local displacement that explains brightness changes. |
| T1447 | Peak signal-to-noise ratio | intro | medium | Measures the reconstruction quality of a compressed or noisy image in decibels. |
| T1448 | Structural similarity index | advanced | high | Measures perceived image similarity by comparing local luminance, contrast, and structure. |
| T1449 | Chroma key | intro | medium | Replaces a solid green or blue background with another image. |
| T1450 | Average hash (perceptual hash) | core | high | Creates a short fingerprint of an image so visually similar images get similar hashes. |
| T1451 | Lanczos resampling | advanced | medium | Resizes images with high quality using a windowed sinc kernel. |
| T1452 | Bayer demosaicing | advanced | high | Reconstructs a full-color image from a camera sensor where each pixel records only one color. |
| T1453 | Local binary patterns | advanced | high | Describes texture by comparing each pixel with its 8 neighbors to form an 8-bit code. |

#### Rendering geometry (29)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1454 | Bresenham's line algorithm | core | medium | Draws a straight line on a pixel grid using only integer arithmetic. |
| T1455 | Midpoint circle algorithm | core | medium | Draws a circle on a pixel grid with integer arithmetic using eight-way symmetry. |
| T1456 | DDA line algorithm | intro | medium | Draws a line on a pixel grid by stepping in equal floating point increments and rounding. |
| T1457 | Xiaolin Wu's line algorithm | advanced | high | Draws antialiased lines by splitting intensity between the two pixels straddling the true line. |
| T1458 | Scanline polygon fill | core | medium | Fills a polygon by computing edge crossings on each row and filling between pairs. |
| T1459 | Z-buffer | core | high | Resolves visibility in 3D rendering by keeping the nearest depth seen at each pixel. |
| T1460 | Ray-sphere intersection | core | medium | Finds where a ray hits a sphere by solving a quadratic, a core step of ray tracing. |
| T1461 | Möller-Trumbore intersection | advanced | high | Quickly tests whether a ray hits a triangle and where, without precomputing the plane. |
| T1462 | Lambertian shading | intro | high | Computes matte surface brightness proportional to the cosine of the angle between the normal and the light. |
| T1463 | Blinn-Phong shading | core | high | Computes shiny surface lighting with ambient, diffuse, and specular highlight terms. |
| T1464 | Barycentric triangle rasterization | core | medium | Determines which pixels lie inside a triangle and interpolates vertex attributes across it. |
| T1465 | Perspective projection | intro | medium | Projects 3D points onto a 2D screen so distant objects appear smaller. |
| T1466 | 2D rotation matrix | intro | low | Rotates points about the origin by an angle. |
| T1467 | Homogeneous transformation matrices | core | medium | Represents translation, rotation, and scaling as matrix products so transforms can be chained. |
| T1468 | Quaternion rotation | advanced | high | Represents 3D rotations compactly without gimbal lock and applies them via quaternion products. |
| T1469 | Slerp | advanced | high | Smoothly interpolates between two rotations at constant angular speed. |
| T1470 | Back-face culling | core | high | Skips drawing triangles that face away from the camera to save rendering work. |
| T1471 | Painter's algorithm | intro | medium | Handles visibility by drawing objects from farthest to nearest so near ones cover far ones. |
| T1472 | Ray marching (sphere tracing) | advanced | high | Renders surfaces defined by signed distance functions by stepping along rays by the safe distance. |
| T1473 | Shadow ray casting | core | high | Determines if a point is in shadow by checking whether a ray toward the light hits another object. |
| T1474 | Sutherland-Hodgman polygon clipping | core | high | Clips a polygon against a convex clipping region edge by edge. |
| T1475 | Ray-AABB slab test | core | high | Quickly tests whether a ray hits an axis-aligned box, used in ray tracing acceleration. |
| T1476 | Gouraud shading | core | high | Smoothly shades polygons by computing lighting at vertices and interpolating colors across faces. |
| T1477 | Schlick's approximation | advanced | high | Approximates how reflectivity rises at grazing angles, used in physically based rendering. |
| T1478 | Snell's law refraction vector | core | high | Computes the bent direction of a ray entering a transparent material, including total internal reflection. |
| T1479 | Rodrigues' rotation formula | advanced | medium | Rotates a 3D vector about an arbitrary axis by a given angle. |
| T1480 | Grid raycasting (Wolfenstein-style) | core | high | Renders a pseudo-3D first-person view of a grid map by casting one ray per screen column. |
| T1481 | Look-at view matrix | core | high | Builds a camera view transform from an eye position, a target, and an up direction. |
| T1482 | Reflection vector | intro | medium | Computes the direction of a ray bouncing off a surface. |

#### Curves noise procedural (26)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1483 | De Casteljau's algorithm | core | medium | Evaluates points on a Bézier curve by repeated linear interpolation of control points. |
| T1484 | Catmull-Rom spline | core | medium | Draws a smooth curve that passes through every given point, used for camera paths and animation. |
| T1485 | B-spline | advanced | medium | Defines smooth curves controlled by points with local control and continuity. |
| T1486 | Perlin noise | core | high | Generates smooth natural-looking pseudorandom variation for procedural textures and terrain. |
| T1487 | Value noise | core | high | Generates smooth random variation by interpolating random values at grid points, for textures and terrain. |
| T1488 | Simplex noise | advanced | high | Faster gradient noise with fewer directional artifacts, computed on a triangular grid. |
| T1489 | Fractal Brownian motion | core | high | Builds natural detail by summing several octaves of noise at doubling frequency and halving amplitude. |
| T1490 | Diamond-square algorithm | core | high | Generates realistic fractal terrain heightmaps on a square grid. |
| T1491 | Midpoint displacement | intro | high | Generates fractal mountain silhouettes or coastlines by recursively offsetting segment midpoints. |
| T1492 | Marching squares | core | high | Extracts contour lines from a 2D scalar field, for maps, metaballs, and level sets. |
| T1493 | Mandelbrot set (escape time) | intro | high | Draws the Mandelbrot fractal by testing which complex numbers stay bounded under z = z^2 + c. |
| T1494 | Julia set | core | high | Draws a Julia fractal by iterating z = z^2 + c with a fixed c from each starting point. |
| T1495 | Chaos game (Sierpinski triangle) | intro | high | Generates the Sierpinski triangle fractal by repeatedly jumping halfway to random triangle corners. |
| T1496 | L-system | core | medium | Grows plant-like and fractal shapes by rewriting symbols with rules and drawing them with turtle commands. |
| T1497 | Smoothstep | intro | medium | Gives a smooth S-shaped transition between 0 and 1 with zero slope at both ends. |
| T1498 | Poisson disk sampling (Bridson) | advanced | high | Places random points that are never closer than a minimum distance, giving natural even spacing. |
| T1499 | Voronoi diagram (nearest seed) | core | medium | Partitions space into regions closest to each seed point, used for textures and maps. |
| T1500 | Wave function collapse | advanced | high | Procedurally generates tile maps that obey local adjacency rules by repeatedly collapsing the most constrained cell. |
| T1501 | Lloyd relaxation | advanced | high | Evens out point spacing by repeatedly moving each point to the centroid of its nearest-point region. |
| T1502 | Worley noise | core | high | Procedural texture where each sample's value is its distance to the nearest random feature point, giving cell or stone patterns. |
| T1503 | Barnsley fern | core | high | Draws a fern fractal by randomly applying four affine maps with set probabilities. |
| T1504 | Koch snowflake | intro | high | Builds a fractal curve by replacing each segment's middle third with two sides of a triangle. |
| T1505 | Dragon curve | core | high | Generates the Heighway dragon fractal from a sequence of left and right turns. |
| T1506 | Phyllotaxis (Vogel's model) | core | high | Arranges points like sunflower seeds using the golden angle for even packing. |
| T1507 | Cellular automaton cave generation | core | high | Generates natural cave maps by smoothing random noise with neighbor-count rules. |
| T1508 | BSP dungeon generation | core | high | Generates dungeon layouts by recursively splitting space and placing rooms in the leaves. |

#### Simulation physics (28)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1509 | Conway's Game of Life | intro | medium | A zero-player cellular automaton where simple birth and survival rules produce complex evolving patterns. |
| T1510 | Elementary cellular automaton | core | medium | One-dimensional cellular automaton where a rule number defines each cell's next state from its neighborhood. |
| T1511 | Langton's ant | intro | high | A turmite that turns on cell colors and flips them, eventually building a repeating highway pattern. |
| T1512 | Boids flocking | core | high | Simulates bird flocking from three local rules of separation, alignment, and cohesion. |
| T1513 | Spring-mass system (Hooke's law) | intro | medium | Simulates the oscillation of a mass on a spring with a restoring force proportional to stretch. |
| T1514 | AABB collision detection | intro | low | Quickly tests whether two axis-aligned rectangles overlap for collision detection in games. |
| T1515 | Elastic circle collision response | core | high | Detects overlapping circles and updates velocities so momentum and energy are conserved. |
| T1516 | Separating axis theorem | advanced | high | Detects collision between convex polygons by checking for any axis where their projections do not overlap. |
| T1517 | Fixed timestep game loop | core | high | Runs physics at a constant time step regardless of frame rate for deterministic, stable simulation. |
| T1518 | SIR epidemic model | core | high | Models the spread of an epidemic through susceptible, infected, and recovered populations. |
| T1519 | Lotka-Volterra model | core | high | Models oscillating predator and prey populations. |
| T1520 | N-body gravity simulation | core | high | Simulates bodies moving under mutual Newtonian gravity, such as planets or stars. |
| T1521 | Ising model (Metropolis) | advanced | high | Simulates ferromagnetism and phase transitions with spins on a lattice flipped by Metropolis rules. |
| T1522 | Abelian sandpile model | core | high | Models self-organized criticality where adding grains causes avalanches of all sizes. |
| T1523 | Forest-fire model | core | high | Models fire spread and regrowth, showing self-organized critical behavior. |
| T1524 | Schelling segregation model | core | high | Shows how mild individual preferences for similar neighbors lead to strong overall segregation. |
| T1525 | Brownian motion simulation | core | medium | Simulates random particle diffusion where mean squared displacement grows linearly with time. |
| T1526 | Wa-Tor | core | high | Agent-based predator-prey simulation of fish and sharks on a toroidal grid. |
| T1527 | Lorenz attractor | core | high | Simulates the chaotic Lorenz system, showing sensitive dependence on initial conditions. |
| T1528 | Logistic map | core | high | Shows how a simple population model moves from stable values to period doubling and chaos. |
| T1529 | Gillespie algorithm | advanced | high | Simulates exact random time trajectories of chemical reactions or birth-death processes. |
| T1530 | Diffusion-limited aggregation | core | high | Grows branching fractal clusters by letting random walkers stick on contact, like frost or mineral deposits. |
| T1531 | Percolation simulation | core | high | Estimates the occupancy probability at which an open path first spans a random grid. |
| T1532 | Kuramoto model | advanced | high | Models how coupled oscillators with different natural frequencies spontaneously synchronize. |
| T1533 | Gray-Scott reaction-diffusion | advanced | high | Simulates two reacting, diffusing chemicals that form spots and stripes like animal coat patterns. |
| T1534 | Galton board | intro | medium | Simulates balls bouncing through pegs to show how the binomial distribution approximates a bell curve. |
| T1535 | Nagel-Schreckenberg model | advanced | high | Cellular automaton model of highway traffic that shows spontaneous traffic jams. |
| T1536 | Sweep and prune | core | high | Speeds up collision detection by sorting object intervals along an axis and testing only overlapping ones. |

#### Games (20)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1537 | Randomized Prim's maze generation | core | medium | Generates a perfect maze by growing from a cell and adding random frontier walls. |
| T1538 | Randomized Kruskal's maze generation | core | medium | Generates a perfect maze by removing walls in random order between unconnected regions. |
| T1539 | Wilson's algorithm (maze) | advanced | high | Generates a uniformly random spanning tree maze using loop-erased random walks. |
| T1540 | Eller's algorithm | advanced | high | Generates perfect mazes row by row using memory for only one row. |
| T1541 | Aldous-Broder algorithm | advanced | high | Generates a uniform spanning tree maze by a random walk that carves into unvisited cells. |
| T1542 | 7-bag randomizer | intro | medium | Deals Tetris pieces by shuffling a bag of all seven so long droughts of any piece cannot happen. |
| T1543 | Nim-sum winning strategy | core | high | Finds the winning move in Nim by making the XOR of the pile sizes zero. |
| T1544 | Sprague-Grundy numbers | advanced | high | Assigns each game position a nimber so sums of impartial games can be solved like Nim. |
| T1545 | Binary tree maze algorithm | intro | medium | Generates a maze by carving north or east at random from each cell, giving a diagonal bias. |
| T1546 | Sidewinder maze algorithm | core | medium | Generates a maze row by row by carving horizontal runs with one upward opening per run. |
| T1547 | Hunt-and-kill maze algorithm | core | medium | Generates mazes by random walking until stuck, then scanning for an unvisited cell next to visited ones. |
| T1548 | Recursive division maze | core | medium | Generates mazes by splitting an open area with walls containing a single gap, recursively. |
| T1549 | Growing tree maze algorithm | advanced | medium | General maze generator whose cell selection rule interpolates between backtracker and Prim styles. |
| T1550 | Pledge algorithm | advanced | high | Escapes a maze from any starting point by wall following while tracking the total turn angle. |
| T1551 | Wythoff's game | advanced | high | Finds the losing positions in two-pile Wythoff Nim using golden ratio pairs. |
| T1552 | Tit for tat (iterated prisoner's dilemma) | core | high | Prisoner's dilemma strategy that cooperates first and then copies the opponent's last move, famous for winning Axelrod's tournament. |
| T1553 | Knuth's Mastermind algorithm | advanced | high | Solves Mastermind in at most five guesses by choosing guesses that minimize the worst-case remaining codes. |
| T1554 | Hi-Lo card counting | core | high | Tracks a blackjack running count to estimate when the remaining deck favors the player. |
| T1555 | Martingale betting system | intro | medium | Betting strategy that doubles the stake after each loss, which fails because of unbounded risk of ruin. |
| T1556 | Recursive shadowcasting field of view | advanced | high | Computes which grid cells are visible from a point in roguelike games by casting shadows from walls. |

</details>

<details>
<summary><b>Applied domains</b> (116)</summary>

#### Finance (32)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1557 | Compound interest | intro | medium | Computes how an investment grows when interest is added to the principal each period. |
| T1558 | Loan amortization (annuity payment formula) | core | high | Computes a fixed periodic loan payment and splits each payment into interest and principal. |
| T1559 | Net present value | core | high | Values a series of future cash flows in today's money to decide whether an investment is worthwhile. |
| T1560 | Internal rate of return | core | high | Finds the discount rate at which an investment's net present value is zero, its effective return. |
| T1561 | Compound annual growth rate | intro | medium | Gives the constant yearly growth rate that takes a starting value to an ending value. |
| T1562 | Black-Scholes formula | advanced | high | Prices European options from stock price, strike, volatility, interest rate, and time. |
| T1563 | Binomial option pricing (Cox-Ross-Rubinstein) | advanced | high | Prices options by working backward through a tree of up and down price moves. |
| T1564 | Kelly criterion | core | high | Chooses the fraction of capital to bet that maximizes long-run growth. |
| T1565 | Moving average crossover | core | medium | Trading signal that buys when a short moving average crosses above a long one and sells on the reverse. |
| T1566 | FIFO cost basis | core | medium | Computes capital gains by matching each sale to the oldest purchased shares first. |
| T1567 | Sharpe ratio | core | high | Measures risk-adjusted return as excess return per unit of volatility. |
| T1568 | Historical value at risk | core | high | Estimates the loss level that is not exceeded with a given confidence, using past returns. |
| T1569 | Rule of 72 | intro | high | Estimates the years for money to double by dividing 72 by the percent interest rate. |
| T1570 | Bond pricing and yield to maturity | core | high | Prices a bond from its coupons and face value, or solves for the yield that matches its price. |
| T1571 | Macaulay duration | advanced | high | Measures a bond's price sensitivity to interest rate changes as the weighted average time of its cash flows. |
| T1572 | Bollinger bands | core | high | Trading indicator marking volatility bands two standard deviations around a moving average. |
| T1573 | Relative strength index | core | high | Momentum indicator measuring recent gains versus losses to flag overbought or oversold markets. |
| T1574 | MACD | core | high | Trend-following momentum indicator from the difference of two exponential moving averages and its signal line. |
| T1575 | Maximum drawdown | core | medium | Measures the largest peak-to-trough loss of an investment, a key risk metric. |
| T1576 | Sortino ratio | advanced | high | Risk-adjusted return measure that penalizes only downside volatility. |
| T1577 | CAPM beta | core | high | Measures a stock's sensitivity to market movements as covariance with the market over market variance. |
| T1578 | Markowitz minimum variance portfolio | advanced | high | Finds asset weights that minimize portfolio risk for the given covariances. |
| T1579 | Monte Carlo option pricing | advanced | high | Prices options by simulating many random price paths and discounting the average payoff. |
| T1580 | Geometric Brownian motion | core | high | Models stock prices as continuously compounded random returns with drift and volatility. |
| T1581 | Implied volatility solver | advanced | high | Finds the volatility that makes an option pricing formula match an observed market price. |
| T1582 | Declining-balance depreciation | intro | medium | Allocates an asset's cost over its useful life for accounting, front-loading the expense. |
| T1583 | Volume-weighted average price | intro | medium | Computes the average trade price weighted by volume, a benchmark for trade execution. |
| T1584 | Order book matching (price-time priority) | core | high | Matches buy and sell limit orders by best price and then arrival time, as in stock exchanges. |
| T1585 | Gordon growth model | core | high | Values a stock as the next dividend divided by the required return minus the growth rate. |
| T1586 | Altman Z-score | core | high | Predicts the likelihood of corporate bankruptcy from five weighted financial ratios. |
| T1587 | Dollar-cost averaging | intro | medium | Invests a fixed amount at regular intervals so more shares are bought when prices are low. |
| T1588 | Effective annual rate | intro | medium | Converts a nominal interest rate with compounding into the true yearly rate. |

#### Calendar time (15)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1589 | Zeller's congruence | core | high | Computes the day of the week for any Gregorian or Julian calendar date. |
| T1590 | Doomsday rule | core | high | Mental method by Conway to find the weekday of any date using anchor days. |
| T1591 | Gauss's Easter algorithm (Computus) | core | high | Computes the date of Easter Sunday for a given year. |
| T1592 | Gregorian leap year rule | intro | medium | Determines whether a year has 366 days under the Gregorian calendar. |
| T1593 | Julian day number | core | high | Converts a calendar date to a continuous day count used by astronomers to compute day differences. |
| T1594 | ISO week number | core | high | Computes the ISO 8601 week of the year, where week 1 contains the year's first Thursday. |
| T1595 | Day of year | intro | low | Computes which day of the year a date is, from 1 to 366. |
| T1596 | Unix timestamp to calendar date | core | high | Converts seconds since 1970-01-01 UTC into a calendar date and time. |
| T1597 | Sakamoto's day-of-week algorithm | core | high | Compact formula for the day of the week of a Gregorian date. |
| T1598 | Moon phase calculation | core | high | Estimates the moon's phase or age in days for a given date. |
| T1599 | Sunrise equation | advanced | high | Computes local sunrise and sunset times from the date, latitude, and longitude. |
| T1600 | Rata Die | core | high | Counts days since a fixed epoch of January 1 of year 1 to simplify calendar arithmetic. |
| T1601 | Excel serial date | intro | medium | Converts between dates and spreadsheet serial numbers counted from 1900, including the leap-year bug. |
| T1602 | Chinese sexagenary cycle | intro | high | Finds the Chinese zodiac animal and stem-branch name of a year in the 60-year cycle. |
| T1603 | Maya Long Count conversion | advanced | high | Converts a date to the Maya Long Count of baktun, katun, tun, uinal, and kin. |

#### Geo (18)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1604 | Haversine formula | core | high | Computes the great-circle distance between two latitude and longitude points on Earth. |
| T1605 | Vincenty's formulae | advanced | high | Computes accurate distances on the Earth's ellipsoid to millimeter precision. |
| T1606 | Equirectangular distance approximation | core | high | Approximates short distances between coordinates by scaling longitude by the cosine of latitude. |
| T1607 | Initial bearing calculation | core | high | Computes the compass direction to travel from one location to another along a great circle. |
| T1608 | Mercator projection | core | high | Projects latitude and longitude onto a flat map preserving angles, as used by web maps. |
| T1609 | Spherical law of cosines distance | core | high | Computes great-circle distance with a single arccos formula. |
| T1610 | Destination point from bearing and distance | core | high | Computes the coordinate reached by traveling a given distance on a given bearing. |
| T1611 | Geodetic to ECEF conversion | advanced | high | Converts latitude, longitude, and height to 3D Earth-centered Cartesian coordinates on the WGS-84 ellipsoid. |
| T1612 | Slippy map tile coordinates | core | high | Converts a location and zoom level to the map tile containing it, as in OpenStreetMap and Google Maps. |
| T1613 | Quadkey | core | high | Encodes a map tile as a string of quadrant digits so prefixes name parent tiles. |
| T1614 | Maidenhead locator | core | high | Encodes a location as a short alphanumeric grid square used by amateur radio operators. |
| T1615 | Open Location Code (Plus Codes) | advanced | high | Encodes a location as a short Plus Code string usable as an address where streets lack names. |
| T1616 | Encoded polyline algorithm | core | high | Compresses a list of coordinates into a compact ASCII string for map APIs. |
| T1617 | Visvalingam-Whyatt algorithm | advanced | medium | Simplifies polylines by repeatedly removing the point that forms the smallest triangle area. |
| T1618 | Cross-track distance | advanced | high | Computes how far a location is off a great-circle route, used in navigation. |
| T1619 | Trilateration | core | high | Finds a position from distances to known reference points, as in GPS. |
| T1620 | Dead reckoning | intro | medium | Estimates the current position from a known start, heading, speed, and elapsed time. |
| T1621 | Degrees-minutes-seconds conversion | intro | low | Converts decimal degree coordinates to degrees, minutes, and seconds notation. |

#### Ratings rankings (24)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1622 | Elo rating system | core | high | Rates player skill in chess and games by updating ratings after each result based on the expected score. |
| T1623 | Glicko rating system | advanced | high | Extends Elo with a rating deviation that tracks the uncertainty in each player's rating. |
| T1624 | TrueSkill (simplified) | advanced | high | Bayesian skill rating for multiplayer games that tracks a mean and uncertainty per player, used in Xbox matchmaking. |
| T1625 | Bayesian average | core | high | Ranks items by average rating shrunk toward a global mean so items with few ratings are not overrated. |
| T1626 | Hacker News ranking | core | high | Ranks news posts so points boost them and age decays them. |
| T1627 | Reddit hot ranking | core | high | Ranks posts by combining a log-scaled vote score with submission time so newer posts rise. |
| T1628 | Borda count | intro | medium | Elects a winner from ranked ballots by awarding points by rank position. |
| T1629 | Instant-runoff voting | core | medium | Elects a majority winner from ranked ballots by repeatedly eliminating the candidate with the fewest first choices. |
| T1630 | Condorcet method | core | medium | Finds a candidate who beats every other candidate head to head, if one exists. |
| T1631 | Schulze method | advanced | high | Condorcet voting method that picks the winner by comparing the strongest paths of pairwise preferences. |
| T1632 | D'Hondt method | core | high | Allocates parliamentary seats to parties in proportion to votes, slightly favoring large parties. |
| T1633 | Sainte-Laguë method | core | high | Allocates seats in proportion to votes using odd divisors, more neutral between large and small parties. |
| T1634 | Gini coefficient | core | high | Measures the inequality of income or wealth on a 0 to 1 scale. |
| T1635 | Herfindahl-Hirschman Index | core | high | Measures market concentration by summing squared market shares, used in antitrust review. |
| T1636 | Copeland's method | core | high | Ranks candidates by pairwise wins minus losses from ranked ballots. |
| T1637 | Ranked pairs | advanced | high | Condorcet method that locks in pairwise victories from strongest to weakest, skipping those that create cycles. |
| T1638 | Largest remainder method | core | high | Allocates seats by quotas and gives leftover seats to the largest fractional remainders. |
| T1639 | Huntington-Hill method | advanced | high | Apportions US House seats among states using a geometric mean priority. |
| T1640 | Banzhaf power index | advanced | high | Measures each voter's real voting power in a weighted voting system by counting swing votes. |
| T1641 | Bradley-Terry model | advanced | high | Estimates the strengths of items from pairwise comparison outcomes. |
| T1642 | Massey ratings | advanced | high | Rates sports teams by a least squares fit of point differentials. |
| T1643 | Colley matrix method | advanced | high | Rates sports teams from win-loss records only, as used in college football BCS rankings. |
| T1644 | Pythagorean expectation | core | high | Estimates a team's expected winning percentage from runs scored and allowed. |
| T1645 | Net Promoter Score | intro | high | Measures customer loyalty from 0 to 10 survey ratings. |

#### Bioinformatics (27)

| ID | Name | Level | Gap | Purpose |
|---|---|---|---|---|
| T1646 | Needleman-Wunsch algorithm | core | high | Finds the optimal global alignment of two biological sequences with match, mismatch, and gap scores. |
| T1647 | Smith-Waterman algorithm | core | high | Finds the best matching local region between two sequences. |
| T1648 | Reverse complement | intro | high | Gives the sequence of the opposite DNA strand read in its 5' to 3' direction. |
| T1649 | GC content | intro | medium | Measures the fraction of G and C bases in DNA, related to stability and gene density. |
| T1650 | k-mer counting | core | medium | Counts all substrings of length k in a sequence, used in assembly, error correction, and genome comparison. |
| T1651 | De Bruijn graph assembly | advanced | high | Reconstructs a genome from short reads by finding a path through overlapping k-mers. |
| T1652 | UPGMA | core | high | Builds a phylogenetic tree from a distance matrix by repeatedly merging the closest clusters. |
| T1653 | Neighbor joining | advanced | high | Builds a phylogenetic tree from distances without assuming a constant rate of evolution. |
| T1654 | Codon translation | intro | high | Translates a DNA or RNA coding sequence into a protein using the genetic code. |
| T1655 | Open reading frame finding | core | high | Finds stretches of DNA that could encode proteins, from a start codon to a stop codon. |
| T1656 | Hardy-Weinberg equilibrium | core | high | Predicts genotype frequencies p^2, 2pq, and q^2 from allele frequencies in a non-evolving population and tests deviations. |
| T1657 | GC skew | advanced | high | Locates the replication origin and terminus of bacterial genomes from the G minus C imbalance. |
| T1658 | Jukes-Cantor distance | advanced | high | Estimates evolutionary distance from the fraction of differing sites, correcting for multiple substitutions. |
| T1659 | Position weight matrix | core | high | Scores how well DNA sites match a binding motif using per-position base log-odds. |
| T1660 | Consensus sequence | intro | medium | Summarizes aligned sequences by the most common base at each position. |
| T1661 | Nussinov algorithm | advanced | high | Predicts RNA secondary structure by maximizing the number of nested base pairs. |
| T1662 | Gotoh affine gap alignment | advanced | high | Aligns sequences with gap open and extend penalties so long gaps are cheaper than many short ones. |
| T1663 | CpG island detection | advanced | high | Finds CG-rich DNA regions often near gene promoters using GC content and the observed to expected CG ratio. |
| T1664 | Wallace rule melting temperature | intro | high | Estimates a short DNA primer's melting temperature as 2 times the AT count plus 4 times the GC count. |
| T1665 | Kyte-Doolittle hydropathy plot | core | high | Identifies hydrophobic protein regions, such as transmembrane segments, by averaging residue hydropathy in windows. |
| T1666 | Phred quality score | core | high | Converts sequencing base-call error probabilities to log-scaled quality scores and back. |
| T1667 | N50 statistic | core | high | Summarizes genome assembly contiguity as the contig length at which half the total length is covered. |
| T1668 | Wright-Fisher model | core | high | Simulates random genetic drift of allele frequencies in a finite population. |
| T1669 | Michaelis-Menten kinetics | core | high | Models enzyme reaction rate as a saturating function of substrate concentration. |
| T1670 | Punnett square | intro | high | Predicts offspring genotype ratios from the two parents' alleles. |
| T1671 | Fitch parsimony algorithm | advanced | high | Computes the minimum number of character changes needed on a given phylogenetic tree. |
| T1672 | BLAST seed-and-extend (simplified) | advanced | high | Rapidly finds similar sequences in a database by extending exact word seeds into high-scoring alignments. |

</details>
