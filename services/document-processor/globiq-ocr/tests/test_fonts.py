"""The bundled fonts must be the exact files the evaluation was tuned with."""
import hashlib
from pathlib import Path

from globiq_ocr.platform_paths import FONT_DIR, bundled_font


def test_bundled_fonts_match_manifest():
    manifest = (FONT_DIR / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    assert manifest, "SHA256SUMS is empty"
    for line in manifest:
        digest, name = line.split(maxsplit=1)
        actual = hashlib.sha256(Path(bundled_font(name)).read_bytes()).hexdigest()
        assert actual == digest, f"{name} differs from the manifest"


def test_generator_only_uses_bundled_fonts():
    from globiq_ocr.evaluation.generator import FONTS, _font
    for family in FONTS:
        for bold in (False, True):
            _font(family, bold)  # raises if a file is missing
    assert all(Path(bundled_font(f)).parent == FONT_DIR for _, r, b in FONTS.values() for f in (r, b))
