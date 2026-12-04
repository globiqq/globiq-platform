"""Independent output allowlists for internal comparison recipients."""


def detail(run):
    return {
        "representation": "DETAILED_COMPARISON",
        "comparison_id": f"cmp-syn-{run.pk}",
        "source_versions": [str(run.invoice_version_id), str(run.packing_version_id)],
        "link_confirmation_id": str(run.link_id),
        "scope": {"lot_ref": run.lot_ref},
        "comparison_outcome": run.comparison_outcome,
        "freshness": "CURRENT",
        "current_reliance": run.current_reliance,
        "differences": [
            {"field": item["field"], "invoice_value": item["invoice_value"],
             "packing_list_value": item["packing_list_value"], "uom": item["uom"]}
            for item in run.differences
        ],
    }


def lifecycle_summary():
    # Reaching this projection requires a committed run and current exact versions.
    # Historical business outcome has no effect on this lifecycle state.
    return {"representation": "LIFECYCLE_SUMMARY",
            "comparison": {"execution_state": "COMPLETED", "freshness": "CURRENT"}}
