# Assignment 6: Medians and Order Statistics & Elementary Data Structures

**Part 1** implements and compares two linear-time selection algorithms:
deterministic **Median of Medians** (worst-case O(n)) and **Randomized
Quickselect** (expected O(n)). **Part 2** implements elementary data
structures from scratch: dynamic arrays, matrices, stacks, queues, singly
linked lists, and rooted trees.

## Contents

| File | Description |
|---|---|
| `selection.py` | Both selection algorithms (three-way partition, duplicate-safe) with correctness tests |
| `benchmark_selection.py` | Timing comparison across sizes and distributions (random / sorted / reverse-sorted / all-equal / few-unique) |
| `results_selection.csv` | Raw benchmark output |
| `data_structures.py` | Array, Matrix, Stack, Queue (circular buffer), SinglyLinkedList, TreeNode — all with correctness tests |
| `REPORT.md` | Design choices, complexity analysis, empirical results, and discussion |

## Requirements

Python 3.7+ — standard library only, no external dependencies.

## How to Run

```bash
# Part 1: correctness tests for both selection algorithms
python3 selection.py

# Part 1: empirical benchmark (prints a table, writes results_selection.csv)
python3 benchmark_selection.py

# Part 2: correctness tests for all data structures
python3 data_structures.py
```

Each script prints `All ... tests passed.` on success.

## Summary of Findings

- Both selection algorithms scale **linearly** in practice, matching theory;
  input order (sorted / reverse-sorted) has no effect on either.
- Randomized Quickselect is **~2.2x faster** than Median of Medians at every
  size and distribution — same O(n) class, smaller constant — which is why
  practical libraries prefer randomized selection.
- Three-way partitioning makes duplicate-heavy inputs *faster*, not
  pathological: an all-equal array finishes in a single partition pass.
- For containers: arrays win on access speed and memory locality but pay
  O(n) for middle edits; linked lists win on O(1) splicing but pay in cache
  misses and pointer overhead. Array-backed stacks are the clear default;
  queues need either a circular buffer (implemented here) or a head+tail
  linked list to avoid O(n) dequeues.

Full analysis and tables are in [REPORT.md](REPORT.md).
