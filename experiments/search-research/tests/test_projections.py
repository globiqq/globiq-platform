import json

import pytest

from globiq_search.loader import mojibake_suspects
from globiq_search.projections import REPRESENTATIONS, build_all_projections, join_audit


def test_joins_have_no_orphans_and_no_row_multiplication(tables):
    audit = join_audit(tables)
    assert (audit["orphans"] == 0).all(), audit[audit["orphans"] != 0]
    assert (audit["row_multiplication"] == 0).all()
    assert audit["parent_key_unique"].all()


def test_unique_entity_ids_and_expected_grains(projections, tables):
    assert {g: len(df) for g, df in projections.items()} == {"product": 279, "listing": 932, "company": 500}
    for grain, df in projections.items():
        assert df["entity_id"].is_unique, grain
        assert (df["grain"] == grain).all()


def test_product_codes_remain_strings_with_leading_zeros(projections):
    codes = projections["product"]["entity_code"]
    assert codes.map(type).eq(str).all() and codes.str.len().eq(6).all()
    assert "020230" in set(codes) and (codes.str.startswith("0")).sum() > 20


def test_status_handling_catalog_visibility_vs_commercial_activity(projections):
    listing = projections["listing"]
    assert listing["status"].value_counts().to_dict() == {"active": 792, "out_of_stock": 96, "inactive": 44}
    assert int(listing["catalog_visible"].sum()) == 888
    assert int(listing["commercially_active"].sum()) == 792
    assert not listing.loc[listing["status"] == "inactive", "catalog_visible"].any()
    assert listing.loc[listing["status"] == "out_of_stock", "catalog_visible"].all()
    assert not listing.loc[listing["status"] == "out_of_stock", "commercially_active"].any()


def test_nulls_are_preserved_not_filled(projections, tables):
    listing = projections["listing"]
    assert listing["maximum_order_quantity"].isna().all()
    assert tables["listings"]["maximum_order_quantity"].isna().all()
    assert listing["price_amount"].map(type).eq(str).all()          # decimals stay strings


def test_all_projection_rows_are_flagged_synthetic_with_release_provenance(projections, config):
    for df in projections.values():
        assert df["is_synthetic"].all()
        assert (df["release_id"] == config["documented_release_id"]).all()


def test_representations_are_nested_and_only_use_declared_fields(projections):
    assert REPRESENTATIONS["A"] == ["name"] and REPRESENTATIONS["B"][:1] == ["name"]
    for df in projections.values():
        assert (df["text_A"].str.len() <= df["text_B"].str.len()).all()
        assert (df["text_B"].str.len() <= df["text_C"].str.len()).all()
        for field in ("name", "description", "spec", "spec_lite"):
            assert field in df.columns


def test_no_boilerplate_prefix_survives_in_clean_names(projections):
    for grain in ("product", "listing"):
        assert not projections[grain]["name"].str.contains("trade sample for", case=False).any()
        assert not projections[grain]["name"].str.startswith("Synthetic trade").any()


def test_projection_build_is_reproducible(tables, config, projections):
    again = build_all_projections(tables, config["documented_release_id"])
    for grain in projections:
        assert projections[grain].equals(again[grain])


def test_listing_inherits_product_description_by_canonical_key(projections, tables):
    p = tables["products"].set_index("external_id")["reference_description"]
    listing = projections["listing"]
    assert (listing["description"] == listing["product_id"].map(p)).all()


def test_company_portfolio_matches_association_rows(projections, tables):
    cp = tables["company_products"]
    sizes = cp.groupby("company_external_id")["source_product_code"].nunique()
    company = projections["company"].set_index("entity_id")
    assert (company["portfolio_size"] == sizes.reindex(company.index)).all()


def test_known_source_encoding_defect_is_detected(tables):
    assert mojibake_suspects(tables["markets"]["name"]) == ["TÃ¼rkiye"]
