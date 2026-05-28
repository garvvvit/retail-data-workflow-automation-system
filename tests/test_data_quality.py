import pandas as pd
import pytest

from src.data_quality import assert_not_empty, assert_unique_key, assert_non_negative


def test_assert_not_empty_passes_for_non_empty_dataframe():
    df = pd.DataFrame({"id": [1]})
    assert_not_empty(df, "sample")


def test_assert_not_empty_fails_for_empty_dataframe():
    df = pd.DataFrame()
    with pytest.raises(ValueError):
        assert_not_empty(df, "sample")


def test_assert_unique_key_detects_duplicates():
    df = pd.DataFrame({"id": [1, 1, 2]})
    with pytest.raises(ValueError):
        assert_unique_key(df, "sample", "id")


def test_assert_non_negative_detects_negative_values():
    df = pd.DataFrame({"amount": [10, -1, 5]})
    with pytest.raises(ValueError):
        assert_non_negative(df, "sample", ["amount"])
