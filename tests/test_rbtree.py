import random

import pytest

from red_black_tree import RedBlackTree

INSERT_SEQUENCE = [10, 5, 15, 3, 7, 12, 18, 1, 4, 6, 8]


class TestRedBlackTree:
    def test_invariants_hold_after_every_insertion(self):
        rb = RedBlackTree()
        for key in INSERT_SEQUENCE:
            rb.insert(key, str(key))
            rb.validate()

    def test_in_order_traversal_matches_sorted_insertion_order(self):
        rb = RedBlackTree()
        for key in INSERT_SEQUENCE:
            rb.insert(key, str(key))
        assert rb.in_order() == sorted((k, str(k)) for k in INSERT_SEQUENCE)

    def test_search_of_a_missing_key_raises_key_error(self):
        rb = RedBlackTree()
        rb.insert(1, "a")
        with pytest.raises(KeyError):
            rb.search(999)

    def test_delete_removes_the_key_and_preserves_invariants(self):
        rb = RedBlackTree()
        for key in INSERT_SEQUENCE:
            rb.insert(key, str(key))
        rb.delete(10)
        rb.validate()
        assert 10 not in rb
        with pytest.raises(KeyError):
            rb.delete(999)

    def test_matches_a_plain_dict_reference_with_invariants_checked_after_every_operation(self):
        """The strongest available correctness check: thousands of
        random insert/delete/search operations are mirrored onto a
        plain Python dict, and after every single insert and
        delete, the full set of red-black invariants (root black,
        no red-red parent-child pair, equal black-height on every
        path) is re-verified from scratch - not just trusted
        because the algorithm didn't crash."""
        rng = random.Random(77)
        rb = RedBlackTree()
        reference = {}

        for _ in range(5000):
            op = rng.choice(["insert", "delete", "search"])
            key = rng.randint(0, 300)

            if op == "insert":
                value = f"v{key}"
                rb.insert(key, value)
                reference[key] = value
                rb.validate()
            elif op == "delete":
                if key in reference:
                    rb.delete(key)
                    del reference[key]
                    rb.validate()
                else:
                    with pytest.raises(KeyError):
                        rb.delete(key)
            else:
                if key in reference:
                    assert rb.search(key) == reference[key]
                else:
                    with pytest.raises(KeyError):
                        rb.search(key)

        assert len(rb) == len(reference)
        assert rb.in_order() == sorted(reference.items())
