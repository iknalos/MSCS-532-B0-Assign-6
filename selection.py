"""
Selection algorithms for the k-th smallest element (order statistics).

Two implementations:
  1. deterministic_select  -- Median of Medians, worst-case O(n)
  2. randomized_select     -- Randomized Quickselect, expected O(n)

Both use a three-way partition (elements < pivot, == pivot, > pivot) so
arrays with many duplicate elements are handled efficiently: the "equal"
block is never recursed into, which prevents the quadratic blowup that a
two-way partition suffers on all-equal inputs.

k is 1-based: k=1 returns the minimum, k=len(arr) returns the maximum.
Neither function mutates the caller's list.

Run this file directly to execute the correctness tests:
    python3 selection.py
"""

import random


# ---------------------------------------------------------------------------
# Shared helper: three-way partition
# ---------------------------------------------------------------------------

def _partition3(arr, pivot):
    """Split arr into (less, equal, greater) relative to pivot. O(n) time."""
    less, equal, greater = [], [], []
    for x in arr:
        if x < pivot:
            less.append(x)
        elif x > pivot:
            greater.append(x)
        else:
            equal.append(x)
    return less, equal, greater


# ---------------------------------------------------------------------------
# Part 1a: Deterministic selection -- Median of Medians, worst-case O(n)
# ---------------------------------------------------------------------------

def _median_of_medians(arr):
    """Choose a pivot guaranteed to be between the 30th and 70th percentile.

    Groups of 5 are sorted individually (constant work per group), their
    medians are collected, and the median of that list is found by a
    recursive call to deterministic selection. The recursion is on n/5
    elements, which combined with the 7n/10 bound on the main recursion
    gives the linear worst case: T(n) <= T(n/5) + T(7n/10) + O(n) = O(n).
    """
    if len(arr) <= 5:
        return sorted(arr)[len(arr) // 2]
    medians = [sorted(arr[i:i + 5])[len(arr[i:i + 5]) // 2]
               for i in range(0, len(arr), 5)]
    return _select(medians, (len(medians) + 1) // 2, deterministic=True)


def _select(arr, k, deterministic):
    """Common recursive skeleton for both algorithms (k is 1-based)."""
    while True:
        if len(arr) == 1:
            return arr[0]
        if deterministic:
            pivot = _median_of_medians(arr)
        else:
            pivot = arr[random.randrange(len(arr))]
        less, equal, greater = _partition3(arr, pivot)
        if k <= len(less):
            arr = less                       # answer is in the < block
        elif k <= len(less) + len(equal):
            return pivot                     # answer equals the pivot
        else:
            k -= len(less) + len(equal)      # answer is in the > block
            arr = greater


def deterministic_select(arr, k):
    """Return the k-th smallest element (1-based) in worst-case O(n) time."""
    if not arr:
        raise ValueError("empty array")
    if not 1 <= k <= len(arr):
        raise ValueError(f"k must be in [1, {len(arr)}], got {k}")
    return _select(list(arr), k, deterministic=True)


# ---------------------------------------------------------------------------
# Part 1b: Randomized selection -- Quickselect, expected O(n)
# ---------------------------------------------------------------------------

def randomized_select(arr, k):
    """Return the k-th smallest element (1-based) in expected O(n) time."""
    if not arr:
        raise ValueError("empty array")
    if not 1 <= k <= len(arr):
        raise ValueError(f"k must be in [1, {len(arr)}], got {k}")
    return _select(list(arr), k, deterministic=False)


# ---------------------------------------------------------------------------
# Correctness tests
# ---------------------------------------------------------------------------

def _test():
    random.seed(42)
    cases = [
        [7],                          # single element
        [2, 1],                       # two elements
        [3, 3, 3, 3, 3],              # all duplicates
        [5, 1, 4, 2, 3],              # small permutation
        list(range(100)),             # sorted
        list(range(100, 0, -1)),      # reverse-sorted
        [random.randrange(10) for _ in range(500)],    # heavy duplicates
        [random.randrange(10**9) for _ in range(1000)],  # large random
        [-5, 0, 5, -5, 0, 5],         # negatives + duplicates
    ]
    for arr in cases:
        expected = sorted(arr)
        for k in range(1, len(arr) + 1):
            d = deterministic_select(arr, k)
            r = randomized_select(arr, k)
            assert d == expected[k - 1], (arr, k, d, expected[k - 1])
            assert r == expected[k - 1], (arr, k, r, expected[k - 1])

    # error handling
    for fn in (deterministic_select, randomized_select):
        for bad in ((([]), 1), ([1, 2], 0), ([1, 2], 3)):
            try:
                fn(*bad)
            except ValueError:
                pass
            else:
                raise AssertionError(f"{fn.__name__}{bad} should raise")

    # inputs must not be mutated
    original = [4, 2, 7, 1]
    deterministic_select(original, 2)
    randomized_select(original, 2)
    assert original == [4, 2, 7, 1]

    print("All selection tests passed.")


if __name__ == "__main__":
    _test()
