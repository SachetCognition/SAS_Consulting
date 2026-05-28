"""Unit tests for string utilities - comprehensive coverage."""
import pytest
from src.core.string_utils import (
    words,
    quotelst,
    commas,
    remove,
    removew,
    nodup,
    prefix,
    suffix,
    match,
)


class TestWords:
    def test_basic(self):
        assert words("hello world foo") == 3

    def test_single_word(self):
        assert words("hello") == 1

    def test_empty_string(self):
        assert words("") == 0

    def test_none_like_empty(self):
        assert words("   ") == 0

    def test_custom_delimiter(self):
        assert words("a,b,c", delim=",") == 3

    def test_custom_delimiter_trailing(self):
        assert words("a,b,c,", delim=",") == 3

    def test_multiple_spaces(self):
        assert words("  hello   world  ") == 2

    def test_tab_delimited(self):
        assert words("a\tb\tc", delim="\t") == 3


class TestQuoteLst:
    def test_basic(self):
        assert quotelst(["a", "b"]) == ['"a"', '"b"']

    def test_empty(self):
        assert quotelst([]) == []

    def test_single_quotes(self):
        assert quotelst(["x"], quote="'") == ["'x'"]

    def test_special_chars(self):
        assert quotelst(["a b", "c,d"]) == ['"a b"', '"c,d"']


class TestCommas:
    def test_basic(self):
        assert commas(["a", "b", "c"]) == "a, b, c"

    def test_single(self):
        assert commas(["a"]) == "a"

    def test_empty(self):
        assert commas([]) == ""


class TestRemove:
    def test_basic(self):
        assert remove("a b c d", "b d") == "a c"

    def test_no_match(self):
        assert remove("a b c", "x y") == "a b c"

    def test_all_removed(self):
        assert remove("a b", "a b") == ""


class TestRemovew:
    def test_basic(self):
        assert removew("hello world foo", "world") == "hello foo"

    def test_not_found(self):
        assert removew("hello world", "xyz") == "hello world"


class TestNodup:
    def test_basic(self):
        assert nodup("a b a c b") == "a b c"

    def test_no_dups(self):
        assert nodup("a b c") == "a b c"

    def test_all_same(self):
        assert nodup("a a a") == "a"


class TestPrefix:
    def test_basic(self):
        assert prefix(["var1", "var2"], "ds.") == ["ds.var1", "ds.var2"]

    def test_empty(self):
        assert prefix([], "pre_") == []


class TestSuffix:
    def test_basic(self):
        assert suffix(["var1", "var2"], "_n") == ["var1_n", "var2_n"]


class TestMatch:
    def test_basic(self):
        assert match(["a", "b", "c"], ["b", "c", "d"]) == ["b", "c"]

    def test_no_match(self):
        assert match(["a", "b"], ["c", "d"]) == []

    def test_preserves_order(self):
        assert match(["c", "a", "b"], ["a", "b"]) == ["a", "b"]
