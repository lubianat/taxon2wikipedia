import pandas as pd
import pytest

from taxon2wikipedia import helper


@pytest.mark.parametrize(
    "authors, expected",
    [
        (["Silva"], "[[Silva]]"),
        (["Silva", "Costa"], "[[Silva]] e [[Costa]]"),
        (["Silva", None, "Costa"], "[[Silva]] e [[Costa]]"),
    ],
)
def test_author_order_with_multiple_common_names(monkeypatch, authors, expected):
    monkeypatch.setattr(helper, "get_gbif_ref", lambda qid, lang: "")
    monkeypatch.setattr(helper, "check_if_has_basionym", lambda qid: None)
    results = pd.DataFrame(
        [
            {
                "taxon_authorLabel.value": author,
                "description_year.value": "1990",
                "taxon_common_name_pt.value": name,
            }
            for name in ["verde", "azul"]
            for author in authors
        ]
    )

    text = helper.render_taxonomy(results, "Q1")

    assert f"[[1990]] por {expected}." in text


def test_basionym_authors_are_deduplicated_separately(monkeypatch):
    monkeypatch.setattr(helper, "get_gbif_ref", lambda qid, lang: "")
    monkeypatch.setattr(helper, "check_if_has_basionym", lambda qid: "Q2")
    results = pd.DataFrame(
        {"taxon_authorLabel.value": ["Silva"], "description_year.value": ["1990"]}
    )
    basionym = pd.DataFrame(
        {
            "taxon_authorLabel.value": ["Silva", "Silva", "Costa", "Costa"],
            "taxon_common_name_pt.value": ["verde", "azul", "verde", "azul"],
            "taxon_name.value": "Example",
            "parent_taxonLabel.value": "Parent",
            "description_year.value": "1980",
        }
    )
    monkeypatch.setattr(helper, "get_results_dataframe_from_wikidata", lambda qid: basionym)

    text = helper.render_taxonomy(results, "Q1")

    assert "[[1990]] por [[Silva]]." in text
    assert "1980 por [[Silva]] e [[Costa]]." in text
