"""
Elementary data structures implemented from scratch (Part 2).

  Array       -- fixed-capacity dynamic array with insert/delete/access
  Matrix      -- 2-D array with get/set and row/column insertion
  Stack       -- LIFO, backed by Array
  Queue       -- FIFO, circular buffer backed by a fixed slot list
  SinglyLinkedList -- insert (head/tail/position), delete, search, traverse
  TreeNode    -- rooted tree via first-child / next-sibling links

Nothing here uses Python's built-in list "for free": list objects are used
only as fixed-size slot storage (allocated once per capacity change, indexed
in O(1)), never via append/insert/pop/remove, so every complexity bound is
the work this code actually performs.

Run this file directly to execute the correctness tests:
    python3 data_structures.py
"""


def _slots(capacity):
    """Allocate a fixed block of storage slots (simulates a raw array)."""
    return [None] * capacity


# ---------------------------------------------------------------------------
# Arrays and matrices
# ---------------------------------------------------------------------------

class Array:
    """Dynamic array: O(1) access/append (amortized), O(n) insert/delete."""

    def __init__(self, capacity=8):
        self._data = _slots(max(capacity, 1))
        self._size = 0

    def __len__(self):
        return self._size

    def _check(self, index, upper):
        if not 0 <= index < upper:
            raise IndexError(f"index {index} out of range for size {self._size}")

    def _grow(self):
        new = _slots(2 * len(self._data))
        for i in range(self._size):
            new[i] = self._data[i]
        self._data = new

    def get(self, index):                     # O(1)
        self._check(index, self._size)
        return self._data[index]

    def set(self, index, value):              # O(1)
        self._check(index, self._size)
        self._data[index] = value

    def append(self, value):                  # amortized O(1)
        if self._size == len(self._data):
            self._grow()                      # occasional O(n) copy
        self._data[self._size] = value
        self._size += 1

    def insert(self, index, value):           # O(n): shift right
        self._check(index, self._size + 1)
        if self._size == len(self._data):
            self._grow()
        for i in range(self._size, index, -1):
            self._data[i] = self._data[i - 1]
        self._data[index] = value
        self._size += 1

    def delete(self, index):                  # O(n): shift left
        self._check(index, self._size)
        value = self._data[index]
        for i in range(index, self._size - 1):
            self._data[i] = self._data[i + 1]
        self._size -= 1
        self._data[self._size] = None
        return value

    def to_list(self):
        return [self._data[i] for i in range(self._size)]


class Matrix:
    """Row-major 2-D array. O(1) element access, O(rows*cols) row/col insert."""

    def __init__(self, rows, cols, fill=0):
        if rows <= 0 or cols <= 0:
            raise ValueError("dimensions must be positive")
        self.rows, self.cols = rows, cols
        self._data = _slots(rows * cols)
        for i in range(rows * cols):
            self._data[i] = fill

    def _index(self, r, c):
        if not (0 <= r < self.rows and 0 <= c < self.cols):
            raise IndexError(f"({r}, {c}) out of range "
                             f"for {self.rows}x{self.cols}")
        return r * self.cols + c

    def get(self, r, c):                      # O(1)
        return self._data[self._index(r, c)]

    def set(self, r, c, value):               # O(1)
        self._data[self._index(r, c)] = value

    def insert_row(self, r, values):          # O(rows*cols): rebuild block
        if len(values) != self.cols:
            raise ValueError("row length mismatch")
        if not 0 <= r <= self.rows:
            raise IndexError(f"row {r} out of range")
        new = _slots((self.rows + 1) * self.cols)
        for i in range(r * self.cols):
            new[i] = self._data[i]
        for j in range(self.cols):
            new[r * self.cols + j] = values[j]
        for i in range(r * self.cols, self.rows * self.cols):
            new[i + self.cols] = self._data[i]
        self._data, self.rows = new, self.rows + 1

    def delete_row(self, r):                  # O(rows*cols)
        if not 0 <= r < self.rows:
            raise IndexError(f"row {r} out of range")
        if self.rows == 1:
            raise ValueError("matrix must keep at least one row")
        new = _slots((self.rows - 1) * self.cols)
        for i in range(r * self.cols):
            new[i] = self._data[i]
        for i in range((r + 1) * self.cols, self.rows * self.cols):
            new[i - self.cols] = self._data[i]
        self._data, self.rows = new, self.rows - 1

    def to_lists(self):
        return [[self.get(r, c) for c in range(self.cols)]
                for r in range(self.rows)]


# ---------------------------------------------------------------------------
# Stacks and queues (array-based)
# ---------------------------------------------------------------------------

class Stack:
    """LIFO stack on a dynamic array. push/pop/peek all O(1) amortized."""

    def __init__(self):
        self._arr = Array()

    def __len__(self):
        return len(self._arr)

    def is_empty(self):
        return len(self._arr) == 0

    def push(self, value):                    # amortized O(1)
        self._arr.append(value)

    def pop(self):                            # O(1): delete at the end
        if self.is_empty():
            raise IndexError("pop from empty stack")
        return self._arr.delete(len(self._arr) - 1)

    def peek(self):                           # O(1)
        if self.is_empty():
            raise IndexError("peek at empty stack")
        return self._arr.get(len(self._arr) - 1)


class Queue:
    """FIFO queue on a circular buffer. enqueue/dequeue O(1) amortized.

    The circular buffer is the point: dequeuing from the front of a plain
    array would shift every element (O(n)); wrapping head/tail indices
    around a fixed block makes both ends O(1).
    """

    def __init__(self, capacity=8):
        self._data = _slots(max(capacity, 1))
        self._head = 0
        self._size = 0

    def __len__(self):
        return self._size

    def is_empty(self):
        return self._size == 0

    def _grow(self):
        new = _slots(2 * len(self._data))
        for i in range(self._size):           # unwrap into the new block
            new[i] = self._data[(self._head + i) % len(self._data)]
        self._data, self._head = new, 0

    def enqueue(self, value):                 # amortized O(1)
        if self._size == len(self._data):
            self._grow()
        self._data[(self._head + self._size) % len(self._data)] = value
        self._size += 1

    def dequeue(self):                        # O(1)
        if self.is_empty():
            raise IndexError("dequeue from empty queue")
        value = self._data[self._head]
        self._data[self._head] = None
        self._head = (self._head + 1) % len(self._data)
        self._size -= 1
        return value

    def front(self):                          # O(1)
        if self.is_empty():
            raise IndexError("front of empty queue")
        return self._data[self._head]


# ---------------------------------------------------------------------------
# Singly linked list
# ---------------------------------------------------------------------------

class _Node:
    __slots__ = ("value", "next")

    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class SinglyLinkedList:
    """Singly linked list. O(1) head ops, O(1) tail insert (tail pointer),
    O(n) search / positional ops."""

    def __init__(self):
        self._head = None
        self._tail = None
        self._size = 0

    def __len__(self):
        return self._size

    def insert_front(self, value):            # O(1)
        self._head = _Node(value, self._head)
        if self._tail is None:
            self._tail = self._head
        self._size += 1

    def insert_back(self, value):             # O(1) via tail pointer
        node = _Node(value)
        if self._tail is None:
            self._head = self._tail = node
        else:
            self._tail.next = node
            self._tail = node
        self._size += 1

    def insert_at(self, index, value):        # O(n): walk to index
        if not 0 <= index <= self._size:
            raise IndexError(f"index {index} out of range")
        if index == 0:
            return self.insert_front(value)
        if index == self._size:
            return self.insert_back(value)
        prev = self._head
        for _ in range(index - 1):
            prev = prev.next
        prev.next = _Node(value, prev.next)
        self._size += 1

    def delete_value(self, value):            # O(n); True if found
        prev, node = None, self._head
        while node is not None:
            if node.value == value:
                if prev is None:
                    self._head = node.next
                else:
                    prev.next = node.next
                if node is self._tail:
                    self._tail = prev
                self._size -= 1
                return True
            prev, node = node, node.next
        return False

    def search(self, value):                  # O(n); index or -1
        node, i = self._head, 0
        while node is not None:
            if node.value == value:
                return i
            node, i = node.next, i + 1
        return -1

    def traverse(self):                       # O(n) generator
        node = self._head
        while node is not None:
            yield node.value
            node = node.next

    def to_list(self):
        return list(self.traverse())


# ---------------------------------------------------------------------------
# Rooted tree (optional part): first-child / next-sibling representation
# ---------------------------------------------------------------------------

class TreeNode:
    """Rooted tree node using linked first-child / next-sibling pointers,
    so a node supports any number of children with just two links."""

    __slots__ = ("value", "first_child", "next_sibling")

    def __init__(self, value):
        self.value = value
        self.first_child = None
        self.next_sibling = None

    def add_child(self, value):               # O(children) append, keeps order
        child = TreeNode(value)
        if self.first_child is None:
            self.first_child = child
        else:
            node = self.first_child
            while node.next_sibling is not None:
                node = node.next_sibling
            node.next_sibling = child
        return child

    def children(self):
        node = self.first_child
        while node is not None:
            yield node
            node = node.next_sibling

    def preorder(self):                       # O(n) over the subtree
        yield self.value
        for child in self.children():
            yield from child.preorder()

    def height(self):
        return 1 + max((c.height() for c in self.children()), default=0)


# ---------------------------------------------------------------------------
# Correctness tests
# ---------------------------------------------------------------------------

def _test():
    # Array
    a = Array(capacity=2)
    for v in [10, 20, 30]:                    # forces a grow
        a.append(v)
    a.insert(1, 15)
    assert a.to_list() == [10, 15, 20, 30]
    assert a.delete(0) == 10 and a.to_list() == [15, 20, 30]
    a.set(0, 99)
    assert a.get(0) == 99 and len(a) == 3
    for bad in (lambda: a.get(3), lambda: a.delete(-1),
                lambda: a.insert(5, 0)):
        try:
            bad()
        except IndexError:
            pass
        else:
            raise AssertionError("expected IndexError")

    # Matrix
    m = Matrix(2, 3, fill=0)
    m.set(1, 2, 42)
    assert m.get(1, 2) == 42
    m.insert_row(1, [7, 8, 9])
    assert m.to_lists() == [[0, 0, 0], [7, 8, 9], [0, 0, 42]]
    m.delete_row(0)
    assert m.to_lists() == [[7, 8, 9], [0, 0, 42]] and m.rows == 2

    # Stack
    s = Stack()
    for v in [1, 2, 3]:
        s.push(v)
    assert s.peek() == 3 and s.pop() == 3 and s.pop() == 2
    assert len(s) == 1 and not s.is_empty()
    assert s.pop() == 1 and s.is_empty()
    try:
        s.pop()
    except IndexError:
        pass
    else:
        raise AssertionError("pop from empty stack should raise")

    # Queue (exercise wraparound: interleave enqueue/dequeue past capacity)
    q = Queue(capacity=4)
    for v in range(3):
        q.enqueue(v)
    assert q.dequeue() == 0 and q.dequeue() == 1
    for v in range(3, 10):                    # wraps, then grows
        q.enqueue(v)
    assert q.front() == 2
    assert [q.dequeue() for _ in range(len(q))] == [2, 3, 4, 5, 6, 7, 8, 9]
    assert q.is_empty()

    # Singly linked list
    ll = SinglyLinkedList()
    ll.insert_back(2)
    ll.insert_front(1)
    ll.insert_back(4)
    ll.insert_at(2, 3)
    assert ll.to_list() == [1, 2, 3, 4] and len(ll) == 4
    assert ll.search(3) == 2 and ll.search(99) == -1
    assert ll.delete_value(1) and ll.delete_value(4)
    assert not ll.delete_value(99)
    assert ll.to_list() == [2, 3]
    ll.insert_back(5)                         # tail pointer still valid
    assert ll.to_list() == [2, 3, 5]

    # Rooted tree
    root = TreeNode("root")
    a_, b_ = root.add_child("a"), root.add_child("b")
    a_.add_child("a1")
    a_.add_child("a2")
    b_.add_child("b1").add_child("b1x")
    assert list(root.preorder()) == ["root", "a", "a1", "a2", "b", "b1", "b1x"]
    assert root.height() == 4

    print("All data structure tests passed.")


if __name__ == "__main__":
    _test()
