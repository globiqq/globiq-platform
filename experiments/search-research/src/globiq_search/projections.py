"""Separate searchable projections for the product, listing and company grains.

Each projection row carries
* ``entity_id`` (canonical UUID) and ``entity_code`` (human-facing code, kept as a string),
* named text *fields* (``name``, ``description``, ``spec``, ``spec_lite``) so that representations can be
  composed and field-boosted by the retrieval code,
* structured (non-text) columns that remain structured filters (status, market, unit, price, stock, MOQ...),
* provenance (release id, synthetic flag).

Representations
---------------
A      name only
B      name + reference description
C      name + reference description + specification/tag text
C_lite same as C but without the templated saleable-unit sentence (isolates boilerplate impact)
"""
from __future__ import annotations

from decimal import Decimal

import pandas as pd

from .textnorm import strip_boilerplate

REPRESENTATIONS: dict[str, list[str]] = {
    "A": ["name"],
    "B": ["name", "description"],
    "C": ["name", "description", "spec"],
    "C_lite": ["name", "description", "spec_lite"],
}
CATALOG_VISIBLE_STATUSES = ("active", "out_of_stock")   # documented policy: inactive listings are out of catalog


def _words(value: str) -> str:
    return value.replace("_", " ").strip()


def _decimal(value) -> Decimal | None:
    return None if value is None else Decimal(str(value))


def heading_of(reference_description: str) -> str:
    """Category heading = text before the first colon of the trade-reference description."""
    return reference_description.split(":", 1)[0].strip()


def compose(row: pd.Series, fields: list[str]) -> str:
    parts, seen = [], set()
    for field in fields:
        value = (row[field] or "").strip()
        if value and value.casefold() not in seen:
            parts.append(value)
            seen.add(value.casefold())
    return " . ".join(parts)


def add_texts(df: pd.DataFrame) -> pd.DataFrame:
    for rep, fields in REPRESENTATIONS.items():
        df[f"text_{rep}"] = df.apply(lambda r, f=fields: compose(r, f), axis=1)
    return df


# ----------------------------------------------------------------------------- products
def build_product_projection(tables: dict[str, pd.DataFrame], release_id: str) -> pd.DataFrame:
    products, listings = tables["products"], tables["listings"]
    by_product = listings.groupby("product_external_id")
    tags = by_product["tags"].apply(lambda s: sorted({t for tl in s for t in tl}))
    n_total = by_product.size()
    n_visible = listings[listings["status"].isin(CATALOG_VISIBLE_STATUSES)].groupby("product_external_id").size()
    n_active = listings[listings["status"] == "active"].groupby("product_external_id").size()
    rows = []
    for p in products.itertuples(index=False):
        spec = p.commercial_specification
        ref = p.reference_description
        tag_words = " ".join(_words(t) for t in tags.get(p.external_id, []))
        lite = " ".join(x for x in (_words(spec["physical_form"]), p.unit.lower(), tag_words) if x)
        definition = strip_boilerplate(spec["saleable_unit_definition"])
        rows.append({
            "entity_id": p.external_id, "entity_code": p.source_product_code, "grain": "product",
            "name_raw": spec["display_name"], "name": strip_boilerplate(spec["display_name"]),
            "heading": heading_of(ref), "description": ref,
            "spec_lite": lite, "spec": f"{lite} . {definition}" if definition else lite,
            "unit": p.unit, "physical_form": spec["physical_form"], "allowed_uoms": list(spec["allowed_uoms"]),
            "tags": tags.get(p.external_id, []),
            "listing_count": int(n_total.get(p.external_id, 0)),
            "visible_listing_count": int(n_visible.get(p.external_id, 0)),
            "active_listing_count": int(n_active.get(p.external_id, 0)),
            "is_synthetic": bool(p.is_synthetic), "release_id": release_id,
        })
    return add_texts(pd.DataFrame(rows).sort_values("entity_id").reset_index(drop=True))


# ----------------------------------------------------------------------------- listings
def build_listing_projection(tables: dict[str, pd.DataFrame], release_id: str) -> pd.DataFrame:
    listings = tables["listings"]
    products = tables["products"].set_index("external_id")
    companies = tables["companies"].set_index("external_id")
    markets = tables["markets"].set_index("code")
    rows = []
    for l in listings.itertuples(index=False):
        product = products.loc[l.product_external_id]
        price = l.price
        basis = Decimal(price["basis_quantity"])
        per_unit = Decimal(price["amount"]) / basis
        tag_words = " ".join(_words(t) for t in l.tags)
        lite = " ".join(x for x in (_words(l.physical_form), l.unit.lower(), tag_words) if x)
        definition = strip_boilerplate(l.description)
        stock = Decimal(l.stock)
        rows.append({
            "entity_id": l.external_id, "entity_code": l.display_code, "grain": "listing",
            "product_id": l.product_external_id, "product_code": l.source_product_code,
            "supplier_id": l.supplier_external_id, "supplier_name": companies.loc[l.supplier_external_id, "name"],
            "market_code": int(l.market_code), "market_name": markets.loc[l.market_code, "name"],
            "name_raw": l.title, "name": strip_boilerplate(l.title),
            "description": product["reference_description"],          # inherited from product by canonical key
            "listing_description": definition,
            "spec_lite": lite, "spec": f"{lite} . {definition}" if definition else lite,
            "tags": list(l.tags), "language": l.language,
            "status": l.status,
            "catalog_visible": l.status in CATALOG_VISIBLE_STATUSES,
            "commercially_active": l.status == "active" and stock > 0,
            "unit": l.unit, "price_amount": price["amount"], "price_currency": price["currency"],
            "price_basis_quantity": price["basis_quantity"], "price_basis_unit": price["basis_unit"],
            "price_per_unit": format(per_unit.quantize(Decimal("0.0001")), "f"),
            "stock": l.stock, "moq": l.moq, "quantity_increment": l.quantity_increment,
            "maximum_order_quantity": l.maximum_order_quantity,                  # nulls preserved
            "is_synthetic": bool(l.is_synthetic), "release_id": release_id,
        })
    return add_texts(pd.DataFrame(rows).sort_values("entity_id").reset_index(drop=True))


# ----------------------------------------------------------------------------- companies
def build_company_projection(tables: dict[str, pd.DataFrame], release_id: str) -> pd.DataFrame:
    companies, roles = tables["companies"], tables["company_roles"].set_index("company_external_id")
    cp = tables["company_products"]
    products = tables["products"].set_index("source_product_code")
    markets = tables["markets"].set_index("code")
    portfolio = cp.groupby("company_external_id")["source_product_code"].apply(lambda s: sorted(set(s)))
    listings = tables["listings"]
    n_listings = listings[listings["status"].isin(CATALOG_VISIBLE_STATUSES)].groupby("supplier_external_id").size()
    rows = []
    for c in companies.itertuples(index=False):
        codes = portfolio.get(c.external_id, [])
        headings = [heading_of(products.loc[code, "reference_description"]) for code in codes]
        descriptions = [products.loc[code, "reference_description"] for code in codes]
        role = roles.loc[c.external_id, "role"]
        country = markets.loc[c.market_code, "name"]
        cleaned = strip_boilerplate(c.description)
        lite = " ".join([role, _words(c.business_type)])
        rows.append({
            "entity_id": c.external_id, "entity_code": c.display_code, "grain": "company",
            "name_raw": c.name, "name": c.name, "brand": c.brand,
            "description": " ; ".join(descriptions),                    # portfolio product reference descriptions
            "portfolio_headings": " ; ".join(headings),
            "spec_lite": lite, "spec": " ".join(x for x in (lite, _words(c.industry_group), country, cleaned) if x),
            "role": role, "business_type": c.business_type, "industry_group": c.industry_group,
            "market_code": int(c.market_code), "market_name": country,
            "portfolio_codes": codes, "portfolio_size": len(codes),
            "visible_listing_count": int(n_listings.get(c.external_id, 0)),
            "profile_language": c.profile_language, "verification_status": c.verification_status,
            "is_synthetic": bool(c.is_synthetic), "release_id": release_id,
        })
    return add_texts(pd.DataFrame(rows).sort_values("entity_id").reset_index(drop=True))


def build_all_projections(tables: dict[str, pd.DataFrame], release_id: str) -> dict[str, pd.DataFrame]:
    return {"product": build_product_projection(tables, release_id),
            "listing": build_listing_projection(tables, release_id),
            "company": build_company_projection(tables, release_id)}


# ----------------------------------------------------------------------------- join audit
def join_audit(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Row-level audit of every canonical join used by the projections (orphans, multiplication, agreement)."""
    P, C, L = tables["products"], tables["companies"], tables["listings"]
    M, R, CP = tables["markets"], tables["company_roles"], tables["company_products"]
    results = []

    def many_to_one(name, child, child_key, parent, parent_key):
        orphans = int((~child[child_key].isin(parent[parent_key])).sum())
        multiplied = None
        try:
            merged = child.merge(parent[[parent_key]], left_on=child_key, right_on=parent_key, how="left",
                                 validate="many_to_one", suffixes=("", "_p"))
            multiplied = len(merged) - len(child)
        except Exception as error:  # pragma: no cover - reported, not raised
            multiplied = f"ERROR: {error}"
        results.append({"join": name, "child_rows": len(child), "orphans": orphans,
                        "row_multiplication": multiplied, "parent_key_unique": bool(parent[parent_key].is_unique)})

    many_to_one("listings.product_external_id -> products.external_id", L, "product_external_id", P, "external_id")
    many_to_one("listings.supplier_external_id -> companies.external_id", L, "supplier_external_id", C, "external_id")
    many_to_one("listings.market_code -> markets.code", L, "market_code", M, "code")
    many_to_one("listings.supplier_role_external_id -> company_roles.external_id", L, "supplier_role_external_id", R, "external_id")
    many_to_one("listings.supplier_product_association_external_id -> company_products.external_id", L,
                "supplier_product_association_external_id", CP, "external_id")
    many_to_one("company_products.source_product_code -> products.source_product_code", CP, "source_product_code", P, "source_product_code")
    many_to_one("company_products.company_external_id -> companies.external_id", CP, "company_external_id", C, "external_id")
    many_to_one("company_products.role_external_id -> company_roles.external_id", CP, "role_external_id", R, "external_id")
    many_to_one("company_products.source_market_code -> markets.code", CP, "source_market_code", M, "code")
    many_to_one("companies.market_code -> markets.code", C, "market_code", M, "code")
    many_to_one("company_roles.company_external_id -> companies.external_id", R, "company_external_id", C, "external_id")

    # semantic agreement checks (not only key existence)
    assoc = CP.set_index("external_id")
    la = L.join(assoc[["company_external_id", "source_product_code", "role_external_id"]], on="supplier_product_association_external_id",
                rsuffix="_assoc")
    prod_code = P.set_index("external_id")["source_product_code"]
    agreements = {
        "listing.source_product_code == product.source_product_code": int((L["source_product_code"] != L["product_external_id"].map(prod_code)).sum()),
        "listing.supplier == association.company": int((la["supplier_external_id"] != la["company_external_id"]).sum()),
        "listing.source_product_code == association.source_product_code": int((la["source_product_code"] != la["source_product_code_assoc"]).sum()),
        "listing.supplier_role == association.role": int((la["supplier_role_external_id"] != la["role_external_id"]).sum()),
        "listing.market_code == supplier company.market_code": int((L["market_code"] != L["supplier_external_id"].map(C.set_index("external_id")["market_code"])).sum()),
    }
    for name, violations in agreements.items():
        results.append({"join": "AGREEMENT " + name, "child_rows": len(L), "orphans": violations,
                        "row_multiplication": 0, "parent_key_unique": True})
    return pd.DataFrame(results)
