"""
Empirical comparison of deterministic vs. randomized selection.

Times both algorithms selecting the median (k = n/2) across input sizes
and distributions (random, sorted, reverse-sorted, all-equal, few-unique),
prints a table, and writes the raw numbers to results_selection.csv.

sorted(arr)[k-1] is also timed as a baseline to show where the O(n)
algorithms overtake Python's highly optimized O(n log n) Timsort.

Run:
    python3 benchmark_selection.py
"""

import csv
import random
import time

from selection import deterministic_select, randomized_select

SIZES = [1_000, 5_000, 10_000, 50_000, 100_000]
TRIALS = 5


def make_input(dist, n):
    if dist == "random":
        return [random.randrange(10**9) for _ in range(n)]
    if dist == "sorted":
        return list(range(n))
    if dist == "reverse-sorted":
        return list(range(n, 0, -1))
    if dist == "all-equal":
        return [7] * n
    if dist == "few-unique":
        return [random.randrange(10) for _ in range(n)]
    raise ValueError(dist)


def time_call(fn, *args):
    start = time.perf_counter()
    fn(*args)
    return time.perf_counter() - start


def sort_select(arr, k):
    return sorted(arr)[k - 1]


def main():
    random.seed(1)
    algos = [("deterministic", deterministic_select),
             ("randomized", randomized_select),
             ("sort-baseline", sort_select)]
    distributions = ["random", "sorted", "reverse-sorted",
                     "all-equal", "few-unique"]

    rows = []
    print(f"{'distribution':<15}{'n':>8}"
          + "".join(f"{name:>16}" for name, _ in algos)
          + "   (mean seconds over {} trials, k = n/2)".format(TRIALS))
    for dist in distributions:
        for n in SIZES:
            k = n // 2
            means = []
            for _, fn in algos:
                total = 0.0
                for _ in range(TRIALS):
                    arr = make_input(dist, n)
                    total += time_call(fn, arr, k)
                means.append(total / TRIALS)
            rows.append([dist, n] + [f"{m:.6f}" for m in means])
            print(f"{dist:<15}{n:>8}"
                  + "".join(f"{m:>16.6f}" for m in means))

    with open("results_selection.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["distribution", "n"] + [name for name, _ in algos])
        writer.writerows(rows)
    print("\nWrote results_selection.csv")


if __name__ == "__main__":
    main()
