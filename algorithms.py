"""Core searching, sorting, duplicate detection, and routing algorithms."""

import heapq


def binary_search(sorted_items, target):
    """Return index of target in a sorted list, or -1 if not found."""
    low = 0
    high = len(sorted_items) - 1
    while low <= high:
        mid = (low + high) // 2
        if sorted_items[mid] == target:
            return mid
        elif sorted_items[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def merge_sort(items, key=None):
    """Return a new list sorted ascending by key; stable merge sort."""
    if len(items) <= 1:
        return list(items)

    mid = len(items) // 2
    left = merge_sort(items[:mid], key=key)
    right = merge_sort(items[mid:], key=key)

    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        left_val = key(left[i]) if key else left[i]
        right_val = key(right[j]) if key else right[j]
        if left_val <= right_val:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])
    return result


def find_duplicates(ids):
    """Return sorted list of duplicate ids in O(n) time."""
    seen = set()
    duplicates = set()
    for item in ids:
        if item in seen:
            duplicates.add(item)
        else:
            seen.add(item)
    return merge_sort(list(duplicates))


def top_k_heaviest(parcels, k):
    """Return ids of the k heaviest parcels (heaviest first, ties by smaller id)."""
    if k <= 0:
        return []
    sorted_parcels = merge_sort(parcels, key=lambda p: (-p[1], p[0]))
    return [p[0] for p in sorted_parcels[:k]]


def build_graph(rows):
    """Build an undirected adjacency dictionary from (town_a, town_b, km) rows."""
    graph = {}
    for town_a, town_b, km in rows:
        dist = int(km)
        graph.setdefault(town_a, {})[town_b] = dist
        graph.setdefault(town_b, {})[town_a] = dist
    return graph


def shortest_route(graph, start, end):
    """Find shortest route using Dijkstra's algorithm with heapq."""
    if start not in graph:
        raise ValueError(f"Unknown town: {start}")
    if end not in graph:
        raise ValueError(f"Unknown town: {end}")
    if start == end:
        return (0, [start])

    pq = [(0, start, [start])]
    visited = set()

    while pq:
        total_km, current, path = heapq.heappop(pq)
        if current in visited:
            continue
        visited.add(current)

        if current == end:
            return (total_km, path)

        for neighbour, weight in graph[current].items():
            if neighbour not in visited:
                heapq.heappush(pq, (total_km + weight, neighbour, path + [neighbour]))

    return (None, [])
