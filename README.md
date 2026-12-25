# red-black-tree

A red-black tree - built entirely from scratch - is a self-
balancing binary search tree that keeps its height at O(log n) by
coloring every node red or black and maintaining a small set of
coloring invariants: the root is black, every red node has only
black children, and every path from a node to any descendant leaf
passes through the same number of black nodes.

## Decisions worth knowing

- **A single shared sentinel `NIL` node represents every leaf,
  not `None`**: every rotation and fix-up rule needs to ask "what
  color is this node" even for a missing child - a black `NIL`
  sentinel lets the same color-inspecting logic work uniformly for
  real nodes and absent leaves, with no separate `None` check
  needed anywhere.
- **The black-height invariant, not just "roughly balanced," is
  what keeps operations O(log n)**: no root-to-leaf path is more
  than twice as long as any other, which follows from no two reds
  in a row plus every path having equal black count together -
  `_fix_insert` and `_fix_delete` exist specifically to restore
  these two invariants, not a looser notion of balance.
- **Deletion needs its own, more elaborate fix-up than insertion**:
  a new node is always red, which can only cause a local red-red
  clash; deleting a node can remove a black node from an entire
  path, breaking the stronger black-height invariant along that
  path - `_fix_delete`'s extra cases exist to restore a count
  that's now wrong somewhere along a path, not just a single clash.

## Usage

```python
from red_black_tree import RedBlackTree

rb = RedBlackTree()
rb.insert(10, "value")
rb.search(10)
rb.delete(10)
rb.in_order()
```

## Tests

`pytest` (5 tests, including 5000 randomized operations with
invariants re-verified after every single insert and delete) plus
an end-to-end demo: 10,000 keys inserted with the tree height
confirmed well within the theoretical O(log n) bound, then half
the keys deleted with invariants still holding afterward.

- `test_matches_a_plain_dict_reference_with_invariants_checked_after_every_operation`
  is the strongest available correctness check for this
  particularly bug-prone algorithm - the full red-black invariant
  set (root black, no red-red parent-child pair, equal black-height
  on every path) is independently re-derived from the tree's actual
  structure after every single operation across thousands of
  random insertions and deletions, not just trusted because nothing
  crashed.

## Known limitations

- Keys must support `<` and `==` comparison; there's no custom
  comparator support for keys that need one.
- `validate()` is O(n) per call (it walks the whole tree), so it's
  meant for testing and verification, not for routine use inside a
  hot path after every operation in production.
