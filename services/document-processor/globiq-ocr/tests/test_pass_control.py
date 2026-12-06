"""v0.9 Stage 4: control of sharpened passes and fill (page_ocr.choose_passes / assemble_blocks).

On Ragab's photographed samples v0.8 returned 2-4x the blocks of v0.7: fragments from dark borders and textures,
read by sharpened passes and added by the fill step on the strength of one confident word. Now:
  - a sharpened pass is primary only when it reads more confident text than the better unsharpened pass (the v0.7
    strength rule extended to the sharpened passes)
  - a filled line needs FILL_MIN_CHARS confident characters, and on pages with more than one other pass it must be
    read the same way by two of them
  - every block records the pass that read it
"""
import pytest

from globiq_ocr.config import Thresholds
from globiq_ocr.layout import build_lines
from globiq_ocr.page_ocr import assemble_blocks, choose_passes
from globiq_ocr.preprocess import Transform
from globiq_ocr.types import Box, Word

V08 = dict(sharpen_gate=False, fill_min_confident_chars=1, fill_require_agreement=False)


def W(t, x, y, conf=95.0, h=40):
    return Word(t, Box(x, y, x + 22 * len(t), y + h), conf)


def L(*words):
    return build_lines(list(words), 0)


def text_of(blocks):
    return [b.text for b in blocks]


def assemble(lines, primary="A", secondary="B", **kw):
    return assemble_blocks(lines, primary, secondary, Transform(), [], 3000, 3000, Thresholds(**kw))


# --- choosing the primary pass ---------------------------------------------------------------------------------

def _lines(**chars):
    return {pid: L(W("x" * n, 100, 100)) for pid, n in chars.items()}


def test_sharpened_pass_is_primary_when_it_reads_more_confident_text():
    assert choose_passes(_lines(A=10, B=12, S1=30, S2=28), True, Thresholds(sharpen_gate=True)) == ("S1", "S2")


def test_sharpened_pass_is_not_primary_when_it_reads_less():
    # with the gate on, e.g. a photo whose texture sharpening turned into fragments: the v0.7 rule between A and B
    gate = Thresholds(sharpen_gate=True)
    assert choose_passes(_lines(A=30, B=12, S1=20, S2=18), True, gate) == ("A", "B")
    assert choose_passes(_lines(A=10, B=30, S1=20, S2=18), True, gate) == ("B", "A")


def test_v07_rule_on_unsharpened_pages_is_unchanged():
    assert choose_passes(_lines(A=10, B=11), False, Thresholds()) == ("A", "B")   # B must beat A by 10%
    assert choose_passes(_lines(A=10, B=12), False, Thresholds()) == ("B", "A")


def test_gate_switched_off_restores_v08():
    assert choose_passes(_lines(A=30, B=12, S1=20, S2=18), True, Thresholds(sharpen_gate=False)) == ("S1", "S2")


# --- fill ---------------------------------------------------------------------------------------------------------

def test_isolated_confident_characters_are_not_filled():
    lines = {"A": L(W("Total", 100, 100)), "B": L(W("Total", 100, 100), W("a", 100, 400), W("ie", 300, 600))}
    assert text_of(assemble(lines)) == ["Total"]


def test_line_with_enough_confident_characters_is_filled_on_a_two_pass_page():
    lines = {"A": L(W("Total", 100, 100)), "B": L(W("Total", 100, 100), W("SELLER:", 100, 400))}
    assert text_of(assemble(lines)) == ["Total", "SELLER:"]


def test_low_confidence_characters_do_not_count():
    lines = {"A": L(W("Total", 100, 100)), "B": L(W("Total", 100, 100), W("ab", 100, 400), W("cdefg", 160, 400, conf=40))}
    assert text_of(assemble(lines)) == ["Total"]


def test_on_a_four_pass_page_a_filled_line_must_be_read_alike_by_two_passes():
    base = W("Total", 100, 100)
    lines = {"S1": L(base), "S2": L(base, W("Ft fan", 100, 700)), "A": L(base, W("SELLER: Ningbo", 100, 400)),
             "B": L(base, W("SELLER:Ningbo", 102, 401))}
    out = assemble(lines, primary="S1", secondary="S2", fill_require_agreement=True)
    assert text_of(out) == ["Total", "SELLER: Ningbo"]     # agreed by A and B (spaces ignored); added once
    assert "Ft fan" not in " ".join(text_of(out))          # one pass only: not added


def test_agreement_requirement_is_off_by_default():
    base = W("Total", 100, 100)
    lines = {"S1": L(base), "S2": L(base, W("Ft fan", 100, 700)), "A": L(base), "B": L(base)}
    assert Thresholds().fill_require_agreement is False
    assert "Ft fan" in text_of(assemble(lines, primary="S1", secondary="S2"))
    assert "Ft fan" not in text_of(assemble(lines, primary="S1", secondary="S2", fill_require_agreement=True))


def test_v08_settings_fill_a_single_confident_character():
    lines = {"A": L(W("Total", 100, 100)), "B": L(W("Total", 100, 100), W("a", 100, 400))}
    assert text_of(assemble(lines, **V08)) == ["Total", "a"]


@pytest.mark.parametrize("fill,min_chars,agree", [(f, m, a) for f in (True, False) for m in (1, 3) for a in (True, False)])
def test_switch_combinations_never_change_text_or_boxes(fill, min_chars, agree):
    base = W("Total", 100, 100)
    lines = {"S1": L(base), "S2": L(base, W("Ft fan", 100, 700)), "A": L(base, W("SELLER: Ningbo", 100, 400)),
             "B": L(base, W("SELLER: Ningbo", 100, 400))}
    out = assemble(lines, primary="S1", secondary="S2", fill_from_other_passes=fill, fill_min_confident_chars=min_chars,
                   fill_require_agreement=agree)
    read = {"Total", "Ft fan", "SELLER: Ningbo"}
    assert set(text_of(out)) <= read and "Total" in text_of(out)
    assert all(b.bbox == [100.0, y, 100.0 + 22 * len(b.text), y + 40] or b.text != "Total" for b in out for y in (100.0,))
    if not fill:
        assert text_of(out) == ["Total"]


# --- traceability ---------------------------------------------------------------------------------------------------

def test_every_block_records_the_pass_that_read_it():
    lines = {"A": L(W("Total", 100, 100)), "B": L(W("Total", 100, 100), W("SELLER:", 100, 400))}
    out = assemble(lines)
    assert [(b.text, b.source_pass) for b in out] == [("Total", "A"), ("SELLER:", "B")]


def test_short_confident_number_is_still_filled():
    # v0.9 finding (dev and held-out): the 3-character rule dropped real short package counts and quantities
    # ('4', '26') that only another pass had read; a confident number is filled whatever its length
    lines = {"A": L(W("Total", 100, 100)), "B": L(W("Total", 100, 100), W("26", 100, 400), W("4", 100, 600))}
    assert text_of(assemble(lines)) == ["Total", "26", "4"]


def test_short_letter_fragments_are_still_not_filled():
    lines = {"A": L(W("Total", 100, 100)), "B": L(W("Total", 100, 100), W("ie", 100, 400), W("T4", 100, 600),
                                                   W("1’", 100, 800))}
    assert text_of(assemble(lines)) == ["Total"]


def test_sharpen_gate_is_off_by_default():
    # v0.9 finding on dev: the strength gate picked unsharpened readings on blurry pages where the sharpened one read
    # amounts, unit prices and quantities better; kept as a switch for real photographed documents
    assert Thresholds().sharpen_gate is False
    assert choose_passes(_lines(A=30, B=12, S1=20, S2=18), True, Thresholds()) == ("S1", "S2")
    assert choose_passes(_lines(A=30, B=12, S1=20, S2=18), True, Thresholds(sharpen_gate=True)) == ("A", "B")
