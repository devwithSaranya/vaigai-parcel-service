"""Benchmark linear list lookup vs binary_search vs set lookup."""

import random
import time
from algorithms import binary_search


def run_benchmark():
    sizes = [1_000, 10_000, 100_000, 1_000_000]
    print(f"{'n':>10} | {'list (s)':>10} | {'binary (s)':>10} | {'set (s)':>10}")
    print("-" * 50)

    for n in sizes:
        data_list = list(range(n))
        data_set = set(data_list)
        targets = [random.randint(0, n - 1) for _ in range(500)]

        t0 = time.perf_counter()
        for x in targets:
            _ = x in data_list
        t_list = time.perf_counter() - t0

        t0 = time.perf_counter()
        for x in targets:
            _ = binary_search(data_list, x)
        t_binary = time.perf_counter() - t0

        t0 = time.perf_counter()
        for x in targets:
            _ = x in data_set
        t_set = time.perf_counter() - t0

        print(f"{n:>10,} | {t_list:>10.6f} | {t_binary:>10.6f} | {t_set:>10.6f}")


if __name__ == "__main__":
    run_benchmark()
