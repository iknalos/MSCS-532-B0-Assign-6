# Assignment 6 Report: Medians and Order Statistics & Elementary Data Structures

## Part 1: Selection Algorithms

### 1.1 Implementation Overview

Both algorithms find the k-th smallest element (1-based) of an array and share
the same skeleton in `selection.py`: pick a pivot, three-way partition the
array into `less` / `equal` / `greater`, and recurse (implemented iteratively)
into the single block that contains the answer. They differ only in how the
pivot is chosen.

**Deterministic selection (Median of Medians).** The array is split into
groups of 5, each group is sorted (constant work per group) and its median
taken, and the pivot is the median of those group medians, found by a
recursive call to the same selection routine. This pivot is guaranteed to be
greater than at least 3/10 of the elements and less than at least 3/10 of the
elements, so each round discards at least 30% of the array.

**Randomized selection (Quickselect).** The pivot is chosen uniformly at
random with `random.randrange`. No guarantee per round, but on average the
pivot lands near the middle.

**Duplicate handling.** The three-way partition is what makes duplicates safe:
all elements equal to the pivot are set aside in the `equal` block and never
recursed into. If k falls inside that block the pivot is returned immediately.
With a classic two-way partition, an all-equal array degrades Quickselect to
Θ(n²); here it terminates in one pass (visible in the benchmark below, where
`all-equal` is the fastest row for both algorithms).

**Edge cases handled:** empty arrays and out-of-range k raise `ValueError`;
single elements, negatives, and heavy-duplicate inputs are covered by tests;
inputs are copied, never mutated.

### 1.2 Time Complexity Analysis

**Why Median of Medians is worst-case O(n).** Let T(n) be the running time.
Each call does:

1. O(n) work to compute group medians,
2. a recursive selection on the n/5 group medians: T(n/5),
3. O(n) partition work,
4. a recursive call on the surviving block.

The pivot is >= 3n/10 elements and <= 3n/10 elements (half of the n/5 group
medians are <= the pivot, and each such median is >= 2 more elements of its
group of 5, giving 3 · n/10). So the surviving block has at most 7n/10
elements, and

T(n) <= T(n/5) + T(7n/10) + cn.

Because 1/5 + 7/10 = 9/10 < 1, the geometric series of level costs is
dominated by the top level: T(n) <= cn · Σ (9/10)^i = 10cn = **O(n)**. The
choice of group size 5 matters: with groups of 3 the fractions sum to 1 and
the recurrence solves to Θ(n log n).

**Why Randomized Quickselect is expected O(n).** A random pivot lands in the
middle half of the array with probability 1/2, in which case the surviving
block has at most 3n/4 elements. So on average, every 2 rounds the problem
shrinks by a factor of 3/4, giving expected cost

E[T(n)] <= E[T(3n/4)] + O(n)  (amortized over the good/bad rounds)

which solves to a geometric series: E[T(n)] = O(n · Σ (3/4)^i) = **O(n)**.
The worst case is Θ(n²) (adversarially unlucky pivots every round), but the
probability of exceeding the expectation by any constant factor decays
exponentially, so it is never observed in practice.

**Constant factors.** Median of Medians pays for its guarantee: every level
does the extra group-sorting pass plus the recursive pivot-selection call, so
its constant is roughly 2-3x that of Quickselect. This is exactly the gap
measured in Section 1.3.

**Space complexity.** Both implementations build `less`/`equal`/`greater`
lists at each level, so they use O(n) auxiliary space (the block sizes decay
geometrically, so the total is a constant times n). Recursion depth is
O(log n) for both — the deterministic guarantee gives it directly, and the
main loop is iterative, so only the median-of-medians pivot call recurses.
An in-place variant (Hoare/Lomuto partitioning) would reduce auxiliary space
to O(1) plus recursion stack, at the cost of the clean duplicate handling.

### 1.3 Empirical Results

Mean wall-clock seconds over 5 trials selecting the median (k = n/2), Python
3.9 on Windows (`benchmark_selection.py`; raw data in
`results_selection.csv`). `sort-baseline` is `sorted(arr)[k-1]`.

| distribution | n | deterministic | randomized | sort-baseline |
|---|---|---|---|---|
| random | 1,000 | 0.000549 | 0.000319 | 0.000072 |
| random | 10,000 | 0.007021 | 0.002742 | 0.000990 |
| random | 100,000 | 0.071235 | 0.031071 | 0.015646 |
| sorted | 10,000 | 0.005617 | 0.002822 | 0.000051 |
| sorted | 100,000 | 0.060095 | 0.029876 | 0.000631 |
| reverse-sorted | 10,000 | 0.006645 | 0.003402 | 0.000081 |
| reverse-sorted | 100,000 | 0.061235 | 0.028182 | 0.000649 |
| all-equal | 10,000 | 0.002639 | 0.000773 | 0.000047 |
| all-equal | 100,000 | 0.023498 | 0.008774 | 0.000541 |
| few-unique | 10,000 | 0.002855 | 0.001766 | 0.000579 |
| few-unique | 100,000 | 0.032550 | 0.011485 | 0.006383 |

**Observations, related to theory:**

1. **Both algorithms scale linearly.** Growing n by 100x (1,000 → 100,000 on
   random input) grows the runtime by ~130x for the deterministic algorithm
   and ~97x for the randomized — consistent with O(n) plus cache effects, and
   clearly not quadratic.
2. **Randomized beats deterministic by ~2.2x everywhere.** Same asymptotic
   class, but Median of Medians pays the group-median pass and the recursive
   pivot call on every level. This is why practical libraries (e.g. C++
   `std::nth_element`) use randomized/introspective selection and keep the
   deterministic algorithm only as a fallback.
3. **Input order barely matters.** Sorted and reverse-sorted inputs run at
   the same speed as random ones for both algorithms — the randomized pivot
   is order-oblivious, and Median of Medians is order-oblivious by
   construction. There is no adversarial ordering, matching the theory.
4. **Duplicates help rather than hurt.** `all-equal` terminates after one
   partition (the whole array lands in the `equal` block) and `few-unique`
   finishes early once the block containing k is homogeneous. This confirms
   the three-way partition removed the classic duplicate pathology.
5. **Timsort wins at these sizes.** The O(n log n) sort baseline is faster
   because it runs in optimized C while the selection loops run in
   interpreted Python — a constant-factor gap of ~50-100x that log n (≈17)
   cannot overcome. On sorted input Timsort is O(n) with a tiny constant,
   which is why that column collapses. The comparison is a useful reminder
   that asymptotics predict scaling, not absolute speed across different
   implementation technologies.

## Part 2: Elementary Data Structures

### 2.1 Implementation Overview

`data_structures.py` implements every structure from scratch: Python lists
are used only as fixed-size slot blocks (allocated whole, indexed in O(1)),
never through `append`/`insert`/`pop`, so the stated complexities are the
work the code actually performs.

- **Array** — dynamic array with `get`/`set`, `append` (doubling growth),
  positional `insert`/`delete` (explicit element shifting).
- **Matrix** — row-major 2-D array over a single flat block; `get`/`set` by
  index arithmetic, `insert_row`/`delete_row` rebuild the block.
- **Stack** — LIFO on top of `Array`; push/pop/peek at the end only.
- **Queue** — circular buffer with wrapping head index; the ring is the
  point, since dequeuing from a plain array front would shift n elements.
- **SinglyLinkedList** — head and tail pointers; `insert_front`,
  `insert_back`, `insert_at`, `delete_value`, `search`, generator `traverse`.
- **TreeNode** (optional part) — rooted tree in the first-child /
  next-sibling representation, so arbitrary branching costs two pointers per
  node; preorder traversal and height included.

### 2.2 Time Complexity of Basic Operations

| Structure | Operation | Complexity | Why |
|---|---|---|---|
| Array | `get` / `set` | O(1) | index arithmetic into a contiguous block |
| Array | `append` | O(1) amortized | doubling: n appends cost <= 2n copies total |
| Array | `insert` / `delete` at i | O(n) | shifts the n-i trailing elements |
| Matrix | `get` / `set` | O(1) | flat offset r·cols + c |
| Matrix | `insert_row` / `delete_row` | O(rows·cols) | rebuilds the flat block |
| Stack | `push` / `pop` / `peek` | O(1) amortized | end-of-array only, nothing shifts |
| Queue | `enqueue` / `dequeue` / `front` | O(1) amortized | head/tail indices wrap; no shifting |
| Linked list | `insert_front` / `insert_back` | O(1) | head pointer / maintained tail pointer |
| Linked list | `insert_at` / `delete_value` / `search` | O(n) | must walk the chain |
| Tree | `add_child` | O(children) | append keeps sibling order (O(1) if prepending) |
| Tree | `preorder` / `height` | O(n) | visits every node once |

### 2.3 Arrays vs. Linked Lists for Stacks and Queues

**Stacks.** The array wins outright. Both give O(1) push/pop, but the array's
elements are contiguous (cache-friendly, no per-element pointer overhead)
while a linked stack pays a node allocation per push and a pointer chase per
pop. The array's only cost is the occasional O(n) doubling copy, which
amortizes to O(1) and can be eliminated by preallocating when the maximum
depth is known.

**Queues.** A *naive* array queue is bad — dequeuing from the front shifts
every element, O(n). The fix is either (a) the circular buffer implemented
here, restoring O(1) at both ends while keeping contiguity, or (b) a linked
list with head and tail pointers, which gives true worst-case O(1) (no
resize spikes) at the cost of allocation and cache misses per operation.
Rule of thumb: circular array for throughput and bounded queues; linked list
when worst-case latency per operation must be flat (e.g. real-time systems)
or sizes swing wildly and memory must be returned immediately.

**General trade-off.** Arrays: O(1) random access, compact memory, fast
iteration; expensive middle insertion and resize spikes. Linked lists: O(1)
insertion/deletion *at a known node* and no resizing; but O(n) access,
~2-3x memory per element for pointers, and poor locality. In practice arrays
win whenever access patterns are index-based or sequential; linked lists win
when elements must be spliced in and out of the middle under live iterators.

### 2.4 Practical Applications

- **Arrays / matrices**: the default container everywhere — lookup tables,
  image bitmaps (a matrix of pixels), adjacency matrices for dense graphs,
  numerical linear algebra (NumPy is exactly a flat block plus index
  arithmetic, as in `Matrix`).
- **Stacks**: function call stacks in every language runtime, undo/redo
  history in editors, matching brackets in parsers and compilers,
  depth-first search, expression evaluation (postfix).
- **Queues**: OS and web-server task scheduling, printer spooling, breadth-
  first search, buffering between producers and consumers (message queues
  like the ones behind every streaming pipeline are circular buffers at
  heart).
- **Linked lists**: LRU caches (splice a node to the front in O(1) on every
  hit), free-block lists in memory allocators, hash-table chaining
  (Assignment 3), music playlists / browser history where cheap middle
  insertion matters more than random access.
- **Rooted trees**: file systems (directory = node, entries = children), the
  HTML/XML DOM, organization charts, parse trees in compilers — all naturally
  variable-arity, which is why the first-child/next-sibling trick is used.

**When to prefer which:** memory-tight and access-heavy → array; unknown or
volatile size with mid-sequence edits → linked list; strict LIFO/FIFO
discipline → stack/queue wrappers rather than exposing a raw container (the
restricted interface prevents bugs); hierarchical data → tree. Ease of
implementation also counts: an array-backed stack is a few lines and hard to
get wrong, while a correct linked structure needs careful pointer surgery
(the tail-pointer maintenance in `delete_value` is the classic trap, and is
explicitly tested).

## Conclusion

Part 1 showed that worst-case O(n) selection is achievable (Median of
Medians) but that the randomized algorithm's smaller constant makes it ~2.2x
faster at every size and distribution tested, with duplicates and adversarial
orderings defused by three-way partitioning. Part 2 showed how the same
efficiency questions play out at the container level: contiguous storage
buys O(1) access and cache speed at the price of O(n) middle edits and resize
spikes, linked storage buys O(1) splicing at the price of locality, and the
right choice is dictated by the access pattern, not by any absolute ranking.
