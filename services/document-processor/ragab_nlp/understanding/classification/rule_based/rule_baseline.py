"""EXPERIMENTAL BASELINE - rule-based document type (title/label matching).

This is the former U4 classifier. Since 2026-11-24 it is NOT the default of the Understanding pipeline and it
is never used as a fallback for the ML classifier. It exists for comparison and evaluation only, and it is
reached only by asking for it explicitly:

    pipeline.load_config(type_method="rules_baseline")        # code
    python ragab_nlp/understanding/pipeline.py ... --type-method rules_baseline   # command line

The scoring and the resolver themselves are unchanged and still live in type_classifier.py.
"""
import sys

sys.dont_write_bytecode = True

from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]))   # understanding/ (matching_view)
import type_classifier  # noqa: E402

METHOD = "rules"


def build_resolver(anchors_path):
    anchors = type_classifier.load_anchors(anchors_path)

    def resolver(matches, zones, declared_given=None, declared_canonical=None, config=None, **_ignored):
        used = (config or {}).get("anchors", anchors)   # the config stays the single source of the anchors in baseline mode
        candidates = type_classifier.score_types(matches, zones, used)
        resolution = type_classifier.resolve_type(candidates, used, declared_given, declared_canonical)
        resolution["role"] = "experimental_baseline"
        return resolution

    resolver.method = METHOD
    resolver.anchors = anchors
    return resolver
