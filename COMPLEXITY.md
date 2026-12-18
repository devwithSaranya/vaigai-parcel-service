# Algorithm Complexity Analysis

| Function | Time Complexity | Space Complexity | Reason |
| :--- | :--- | :--- | :--- |
| `binary_search` | O(log n) | O(1) | Halves the search space on each iteration using only index pointers. |
| `merge_sort` | O(n log n) | O(n) | Splits the list into log n levels and merges n items into a new list. |
| `find_duplicates` | O(n) | O(n) | Scans the list once using hash sets for O(1) average lookups. |
| `top_k_heaviest` | O(n log n) | O(n) | Sorts the parcel list with `merge_sort` and slices the first `k` items. |
| `shortest_route` | O((V + E) log V) | O(V + E) | Dijkstra with a binary heap visits each vertex/edge with log V heap operations. |
