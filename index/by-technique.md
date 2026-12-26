# Find a reference implementation by technique

For a guided study sequence, use [ICPC University’s practice index](https://u.icpc.global/problems/) and [mapped starter set](https://u.icpc.global/problems/starter-set/). This page helps you find relevant examples in this submission archive after attempting a problem.

| Technique | Judge problem | What to look for | Reference |
| --- | --- | --- | --- |
| Breadth-first search | [UVa 429, Word Transformation](https://onlinejudge.org/external/4/429.pdf) | Explain why the first visit fixes the shortest distance when every move has equal cost. | [Source](../uva/429.cpp) |
| Weighted shortest paths | [UVa 10986, Sending email](https://onlinejudge.org/external/109/10986.pdf) | Compare the priority rule with unweighted BFS. Check how the code handles an unreachable vertex. | [Source](../uva/10986.cpp) |
| 0/1 knapsack | [UVa 11517, Exact Change](https://onlinejudge.org/external/115/11517.pdf) | Track the fewest items per reachable total. Decide which update order prevents reusing an item. | [Source](../uva/11517.cpp) |
| Interval dynamic programming | [UVa 10003, Cutting Sticks](https://onlinejudge.org/external/100/10003.pdf) | Count the number of intervals and the positions tried for each first cut. | [Source](../uva/10003.cpp) |
| Fenwick trees | [Codeforces 61E, Enemy is weak](https://codeforces.com/problemset/problem/61/E) | Count compatible elements on each side of a candidate midpoint. | [Source](../codeforces/61E.cpp) |
| Disjoint sets | [Codeforces 455C, Civilization](https://codeforces.com/problemset/problem/455/C) | Explain what information must survive when two components merge. | [Source](../codeforces/455C.cpp) |

[Back to the full problem catalog](problems.csv)
