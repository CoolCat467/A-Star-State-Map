"""Unit tests for elapsed module."""

from __future__ import annotations

from state_map.server import combine_end


class TestCombineEnd:
    """Tests for combine_end function."""

    __slots__ = ()

    def test_single_item(self) -> None:
        """Test joining a single item."""
        assert combine_end(["item"]) == "item"

    def test_two_items(self) -> None:
        """Test joining two items."""
        assert combine_end(iter(("first", "second"))) == "first and second"

    def test_three_items(self) -> None:
        """Test joining three items."""
        result = combine_end(["first", "second", "third"])
        assert result == "first, second, and third"

    def test_four_items(self) -> None:
        """Test joining four items."""
        result = combine_end(["a", "b", "c", "d"])
        assert result == "a, b, c, and d"

    def test_custom_final_word(self) -> None:
        """Test using a custom final word."""
        result = combine_end(["first", "second"], final="or")
        assert result == "first or second"

    def test_custom_final_word_three_items(self) -> None:
        """Test custom final word with three items."""
        result = combine_end(("a", "b", "c"), final="or")
        assert result == "a, b, or c"

    def test_empty_list(self) -> None:
        """Test joining an empty list."""
        assert combine_end([]) == ""

    def test_converts_to_strings(self) -> None:
        """Test that non-string items are converted to strings."""
        result = combine_end((1, 2, 3))
        assert result == "1, 2, and 3"

    def test_mixed_types(self) -> None:
        """Test mixing different types."""
        result = combine_end(["item", 42, "thing"])
        assert result == "item, 42, and thing"
