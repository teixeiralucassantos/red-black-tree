"""A red-black tree - built from scratch - is a self-balancing
binary search tree that keeps its height at O(log n) by coloring
every node red or black and maintaining a small set of coloring
invariants: the root is black, every red node has only black
children, and every path from a node to any descendant leaf passes
through the same number of black nodes.

## Why a single shared sentinel `NIL` node represents every leaf,
rather than using `None`

Every rotation and fix-up rule in a red-black tree needs to ask
"what color is this node" even when that node is a leaf's missing
child - treating every missing child as a black `NIL` sentinel
(rather than `None`, which has no color) means the same fix-up
logic that inspects a node's color works uniformly whether that
node is a real node or an absent leaf, with no separate `None`
check needed at every step. `NIL`'s parent pointer is also kept
updated during rotations so that fix-up logic walking upward from
a newly-inserted or newly-deleted position can always find its way
back toward the root, even starting from a sentinel.

## Why the black-height invariant - not just "roughly balanced" -
is what keeps operations O(log n)

The core guarantee a red-black tree provides is that no root-to-
leaf path is more than twice as long as any other, which follows
from two of its invariants together: no two reds in a row (so a
path can't be padded with free red nodes) and every path having the
same black count (so there's a firm lower bound on every path's
contribution of black nodes). `_fix_insert` and `_fix_delete`
exist specifically to restore these two invariants after an
insertion or deletion disturbs them - every rotation and recolor
they perform is in service of re-establishing exactly this
guarantee, not the looser idea of "fairly balanced."

## Why deletion needs its own, more elaborate fix-up than
insertion does

Inserting a new node is always red, which can violate the "no two
reds in a row" rule but never immediately breaks the black-height
invariant - a single rotation or recoloring pass up from the new
node is enough to fix that one local violation. Deleting a node
can remove a black node from a path, which breaks the stronger
black-height invariant along that entire path - `_fix_delete`'s
extra cases (depending on the color and children of the deleted
node's sibling) exist because restoring a *count* that's now wrong
somewhere along a path needs more structural cases than fixing a
single local color clash does.
"""

from __future__ import annotations

__all__ = ["RedBlackTree"]

RED = "RED"
BLACK = "BLACK"


class _Node:
    __slots__ = ("key", "value", "color", "left", "right", "parent")

    def __init__(self, key, value, color, left=None, right=None, parent=None):
        self.key = key
        self.value = value
        self.color = color
        self.left = left
        self.right = right
        self.parent = parent


class RedBlackTree:
    def __init__(self):
        self._nil = _Node(None, None, BLACK)
        self._nil.left = self._nil
        self._nil.right = self._nil
        self._nil.parent = self._nil
        self._root = self._nil
        self._size = 0

    def __len__(self):
        return self._size

    def _rotate_left(self, x):
        y = x.right
        x.right = y.left
        if y.left is not self._nil:
            y.left.parent = x
        y.parent = x.parent
        if x.parent is self._nil:
            self._root = y
        elif x is x.parent.left:
            x.parent.left = y
        else:
            x.parent.right = y
        y.left = x
        x.parent = y

    def _rotate_right(self, x):
        y = x.left
        x.left = y.right
        if y.right is not self._nil:
            y.right.parent = x
        y.parent = x.parent
        if x.parent is self._nil:
            self._root = y
        elif x is x.parent.right:
            x.parent.right = y
        else:
            x.parent.left = y
        y.right = x
        x.parent = y

    def insert(self, key, value):
        parent = self._nil
        current = self._root
        while current is not self._nil:
            parent = current
            if key == current.key:
                current.value = value
                return
            current = current.left if key < current.key else current.right

        node = _Node(key, value, RED, self._nil, self._nil, parent)
        if parent is self._nil:
            self._root = node
        elif key < parent.key:
            parent.left = node
        else:
            parent.right = node

        self._size += 1
        self._fix_insert(node)

    def _fix_insert(self, z):
        while z.parent.color == RED:
            if z.parent is z.parent.parent.left:
                uncle = z.parent.parent.right
                if uncle.color == RED:
                    z.parent.color = BLACK
                    uncle.color = BLACK
                    z.parent.parent.color = RED
                    z = z.parent.parent
                else:
                    if z is z.parent.right:
                        z = z.parent
                        self._rotate_left(z)
                    z.parent.color = BLACK
                    z.parent.parent.color = RED
                    self._rotate_right(z.parent.parent)
            else:
                uncle = z.parent.parent.left
                if uncle.color == RED:
                    z.parent.color = BLACK
                    uncle.color = BLACK
                    z.parent.parent.color = RED
                    z = z.parent.parent
                else:
                    if z is z.parent.left:
                        z = z.parent
                        self._rotate_right(z)
                    z.parent.color = BLACK
                    z.parent.parent.color = RED
                    self._rotate_left(z.parent.parent)
        self._root.color = BLACK

    def _find_node(self, key):
        current = self._root
        while current is not self._nil and key != current.key:
            current = current.left if key < current.key else current.right
        return current

    def search(self, key):
        node = self._find_node(key)
        if node is self._nil:
            raise KeyError(key)
        return node.value

    def __contains__(self, key):
        return self._find_node(key) is not self._nil

    def _transplant(self, u, v):
        if u.parent is self._nil:
            self._root = v
        elif u is u.parent.left:
            u.parent.left = v
        else:
            u.parent.right = v
        v.parent = u.parent

    def _minimum(self, node):
        while node.left is not self._nil:
            node = node.left
        return node

    def delete(self, key):
        z = self._find_node(key)
        if z is self._nil:
            raise KeyError(key)

        y = z
        y_original_color = y.color

        if z.left is self._nil:
            x = z.right
            self._transplant(z, z.right)
        elif z.right is self._nil:
            x = z.left
            self._transplant(z, z.left)
        else:
            y = self._minimum(z.right)
            y_original_color = y.color
            x = y.right
            if y.parent is z:
                x.parent = y
            else:
                self._transplant(y, y.right)
                y.right = z.right
                y.right.parent = y
            self._transplant(z, y)
            y.left = z.left
            y.left.parent = y
            y.color = z.color

        self._size -= 1
        if y_original_color == BLACK:
            self._fix_delete(x)

    def _fix_delete(self, x):
        while x is not self._root and x.color == BLACK:
            if x is x.parent.left:
                sibling = x.parent.right
                if sibling.color == RED:
                    sibling.color = BLACK
                    x.parent.color = RED
                    self._rotate_left(x.parent)
                    sibling = x.parent.right
                if sibling.left.color == BLACK and sibling.right.color == BLACK:
                    sibling.color = RED
                    x = x.parent
                else:
                    if sibling.right.color == BLACK:
                        sibling.left.color = BLACK
                        sibling.color = RED
                        self._rotate_right(sibling)
                        sibling = x.parent.right
                    sibling.color = x.parent.color
                    x.parent.color = BLACK
                    sibling.right.color = BLACK
                    self._rotate_left(x.parent)
                    x = self._root
            else:
                sibling = x.parent.left
                if sibling.color == RED:
                    sibling.color = BLACK
                    x.parent.color = RED
                    self._rotate_right(x.parent)
                    sibling = x.parent.left
                if sibling.right.color == BLACK and sibling.left.color == BLACK:
                    sibling.color = RED
                    x = x.parent
                else:
                    if sibling.left.color == BLACK:
                        sibling.right.color = BLACK
                        sibling.color = RED
                        self._rotate_left(sibling)
                        sibling = x.parent.left
                    sibling.color = x.parent.color
                    x.parent.color = BLACK
                    sibling.left.color = BLACK
                    self._rotate_right(x.parent)
                    x = self._root
        x.color = BLACK

    def in_order(self):
        """Returns every `(key, value)` pair in ascending key order."""
        result = []

        def _walk(node):
            if node is self._nil:
                return
            _walk(node.left)
            result.append((node.key, node.value))
            _walk(node.right)

        _walk(self._root)
        return result

    def black_height(self):
        """Returns the number of black nodes on every root-to-leaf
        path (ignoring NIL), which is well-defined only if the
        black-height invariant holds; used to verify correctness."""
        def _height(node):
            if node is self._nil:
                return 1
            left_height = _height(node.left)
            right_height = _height(node.right)
            if left_height != right_height:
                raise AssertionError("black-height invariant violated")
            return left_height + (1 if node.color == BLACK else 0)

        return _height(self._root)

    def validate(self):
        """Raises `AssertionError` if any red-black invariant is
        violated; returns `True` otherwise."""
        if self._root.color != BLACK:
            raise AssertionError("root is not black")

        def _check(node):
            if node is self._nil:
                return
            if node.color == RED:
                if node.left.color == RED or node.right.color == RED:
                    raise AssertionError("red node has a red child")
            _check(node.left)
            _check(node.right)

        _check(self._root)
        self.black_height()
        return True
