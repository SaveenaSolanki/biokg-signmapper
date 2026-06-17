"""Tests for biokg_signmapper.core."""

import pandas as pd
import pytest

from biokg_signmapper.core import (
    SIGNS,
    map_edges,
    map_sign,
    normalize_relation,
    summarize_signs,
)


class TestNormalizeRelation:
    """Tests for normalize_relation()."""

    def test_lowercase_and_strip(self):
        assert normalize_relation("  Binds  ") == "binds"

    def test_trailing_punctuation(self):
        assert normalize_relation("Activates;") == "activates"

    def test_multiple_punctuation(self):
        assert normalize_relation("Inhibits!?") == "inhibits"

    def test_nan_input(self):
        assert normalize_relation(float("nan")) == ""

    def test_none_via_pd_na(self):
        assert normalize_relation(pd.NA) == ""

    def test_empty_string(self):
        assert normalize_relation("") == ""

    def test_mixed_case(self):
        assert normalize_relation("Phosphorylates") == "phosphorylates"


class TestMapSign:
    """Tests for map_sign()."""

    # Known activation words
    @pytest.mark.parametrize(
        "raw,expected",
        [
            ("activates", "activation"),
            ("stimulates", "activation"),
            ("upregulates", "activation"),
            ("enhances", "activation"),
            ("induces", "activation"),
            ("promotes", "activation"),
            ("potentiates", "activation"),
        ],
    )
    def test_activation_words(self, raw, expected):
        assert map_sign(raw) == expected

    # Known inhibition words
    @pytest.mark.parametrize(
        "raw,expected",
        [
            ("inhibits", "inhibition"),
            ("blocks", "inhibition"),
            ("antagonizes", "inhibition"),
            ("suppresses", "inhibition"),
            ("downregulates", "inhibition"),
            ("represses", "inhibition"),
        ],
    )
    def test_inhibition_words(self, raw, expected):
        assert map_sign(raw) == expected

    # Known increase words
    @pytest.mark.parametrize(
        "raw,expected",
        [
            ("increases", "increase"),
            ("raises", "increase"),
            ("elevates", "increase"),
        ],
    )
    def test_increase_words(self, raw, expected):
        assert map_sign(raw) == expected

    # Known decrease words
    @pytest.mark.parametrize(
        "raw,expected",
        [
            ("decreases", "decrease"),
            ("lowers", "decrease"),
            ("knockdown", "decrease"),
            ("knockout", "decrease"),
        ],
    )
    def test_decrease_words(self, raw, expected):
        assert map_sign(raw) == expected

    # Known association words
    @pytest.mark.parametrize(
        "raw,expected",
        [
            ("binds", "association"),
            ("phosphorylates", "association"),
            ("interacts", "association"),
            ("regulates", "association"),
            ("modulates", "association"),
            ("catalyzes", "association"),
        ],
    )
    def test_association_words(self, raw, expected):
        assert map_sign(raw) == expected

    def test_unknown_relation(self):
        assert map_sign("floobinates") == "unknown"

    def test_empty_returns_unknown(self):
        assert map_sign("") == "unknown"

    def test_custom_mapping_override(self):
        custom = {"floobinates": "activation", "binds": "inhibition"}
        # custom takes precedence over default
        assert map_sign("binds", custom_mapping=custom) == "inhibition"
        assert map_sign("floobinates", custom_mapping=custom) == "activation"

    def test_custom_mapping_falls_back_to_default(self):
        custom = {"floobinates": "increase"}
        # binds not in custom, should use default
        assert map_sign("binds", custom_mapping=custom) == "association"

    def test_normalization_applied_before_lookup(self):
        assert map_sign("  ACTIVATES!  ") == "activation"


class TestMapEdges:
    """Tests for map_edges()."""

    def test_adds_sign_column(self):
        df = pd.DataFrame(
            {
                "source": ["A", "B"],
                "target": ["C", "D"],
                "relation": ["activates", "inhibits"],
            }
        )
        result = map_edges(df)
        assert "sign" in result.columns
        assert list(result["sign"]) == ["activation", "inhibition"]

    def test_preserves_original_columns(self):
        df = pd.DataFrame(
            {
                "source": ["EGFR"],
                "target": ["GRB2"],
                "relation": ["binds"],
            }
        )
        result = map_edges(df)
        assert "source" in result.columns
        assert "target" in result.columns
        assert "relation" in result.columns
        assert result.loc[0, "source"] == "EGFR"

    def test_custom_column_names(self):
        df = pd.DataFrame(
            {
                "head": ["X"],
                "tail": ["Y"],
                "rel": ["stimulates"],
            }
        )
        result = map_edges(df, source_col="head", target_col="tail", relation_col="rel")
        assert list(result["sign"]) == ["activation"]

    def test_custom_mapping_passed_through(self):
        df = pd.DataFrame(
            {
                "source": ["A"],
                "target": ["B"],
                "relation": ["custom_rel"],
            }
        )
        custom = {"custom_rel": "inhibition"}
        result = map_edges(df, custom_mapping=custom)
        assert list(result["sign"]) == ["inhibition"]

    def test_does_not_mutate_original(self):
        df = pd.DataFrame(
            {
                "source": ["A"],
                "target": ["B"],
                "relation": ["binds"],
            }
        )
        _ = map_edges(df)
        assert "sign" not in df.columns


class TestSummarizeSigns:
    """Tests for summarize_signs()."""

    def test_all_standard_signs_present(self):
        df = pd.DataFrame({"sign": ["activation", "inhibition"]})
        result = summarize_signs(df)
        # Should contain all 6 standard signs
        assert set(result["sign"]) == SIGNS
        assert len(result) == len(SIGNS)

    def test_counts_are_correct(self):
        df = pd.DataFrame(
            {"sign": ["activation", "activation", "inhibition", "unknown"]}
        )
        result = summarize_signs(df)
        assert result.loc[result["sign"] == "activation", "count"].values[0] == 2
        assert result.loc[result["sign"] == "inhibition", "count"].values[0] == 1
        assert result.loc[result["sign"] == "unknown", "count"].values[0] == 1
        assert result.loc[result["sign"] == "association", "count"].values[0] == 0

    def test_percentage_calculation(self):
        df = pd.DataFrame({"sign": ["activation"] * 5 + ["inhibition"] * 5})
        result = summarize_signs(df)
        act = result.loc[result["sign"] == "activation"]
        inh = result.loc[result["sign"] == "inhibition"]
        assert act["pct"].values[0] == 50.0
        assert inh["pct"].values[0] == 50.0

    def test_empty_dataframe(self):
        df = pd.DataFrame({"sign": []})
        result = summarize_signs(df)
        assert set(result["sign"]) == SIGNS
        assert (result["count"] == 0).all()
        assert (result["pct"] == 0.0).all()
