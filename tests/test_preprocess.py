import cv2
import numpy as np

from globiq_ocr.preprocess import prepare
from globiq_ocr.quality import assess_page
from globiq_ocr.types import Box
from helpers import text_image

LINES = [(200, 250 + 80 * i, f"Commercial Invoice line {i} Fresh Oranges 100 Cartons") for i in range(25)]


def _prep(img, dpi=300):
    return prepare(img, assess_page(img, dpi), dpi)


def _gray_corr(a, b):
    a = cv2.resize(a, (400, 560)).astype(float); b = cv2.resize(b, (400, 560)).astype(float)
    return np.corrcoef(a.ravel(), b.ravel())[0, 1]


def test_rotation_90_and_180_restored():
    up = text_image(LINES)
    up_gray = cv2.cvtColor(up, cv2.COLOR_RGB2GRAY)
    for k in (1, 2):
        p = _prep(np.ascontiguousarray(np.rot90(up, k)))
        assert p.rotation_deg in (90, 180, 270)
        assert _gray_corr(p.gray_oriented, up_gray) > 0.8, k


def test_deskew():
    img = text_image(LINES)
    m = cv2.getRotationMatrix2D((1240, 1754), 4, 1.0)
    img = cv2.warpAffine(img, m, (2480, 3508), borderValue=(255, 255, 255))
    p = _prep(img)
    assert abs(p.deskew_deg - 4) < 0.7


def test_box_roundtrip_through_rotation_and_deskew():
    img = text_image(LINES)
    m = cv2.getRotationMatrix2D((1240, 1754), 3, 1.0)
    img = np.ascontiguousarray(np.rot90(cv2.warpAffine(img, m, (2480, 3508), borderValue=(255, 255, 255)), 1))
    p = _prep(img)
    orig = Box(500.0, 700.0, 900.0, 760.0)
    fwd = p.transform.to_prepared(orig)
    back = p.transform.to_original(fwd)
    # bounding boxes of rotated boxes grow; centres must round-trip and the original stay inside
    assert abs(back.center[0] - orig.center[0]) < 2 and abs(back.center[1] - orig.center[1]) < 2
    assert back.x0 <= orig.x0 + 1 and back.y0 <= orig.y0 + 1 and back.x1 >= orig.x1 - 1 and back.y1 >= orig.y1 - 1


def test_low_dpi_upscaled():
    img = text_image(LINES, size=(1240, 1754), font_px=21)
    p = _prep(img, dpi=150)
    assert p.upscale == 2.0
    assert p.gray_oriented.shape[0] >= 3500


def test_cleaned_removes_ruling_lines():
    img = text_image(LINES)
    cv2.line(img, (100, 1437), (2380, 1437), (0, 0, 0), 4)  # in the gap between text lines
    p = _prep(img)
    row = p.cleaned[1432:1443, 150:2300]
    assert (row < 128).mean() < 0.05


def test_low_res_upright_page_is_not_turned_over():
    # a 100 DPI upright page that Tesseract OSD alone reported as needing a 180 degree turn
    from PIL import Image
    img = np.array(Image.open("tests/fixtures/low_res_upright_invoice.png").convert("RGB"))
    p = prepare(img, assess_page(img, 100), 100)
    assert p.rotation_deg == 0


def test_dark_header_is_inverted_in_cleaned_pass():
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (1240, 1754), "white")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 1240, 260], fill=(20, 50, 140))
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
    d.text((80, 90), "CREDIT NOTE", fill="white", font=f)
    d.text((80, 600), "Body text line here", fill="black", font=f)
    arr = np.array(img)
    p = prepare(arr, assess_page(arr, 150), 150)
    import pytesseract
    assert np.median(p.cleaned[10:2 * 60, 2 * 600:2 * 1200]) > 200   # header background now light
    assert "CREDIT NOTE" in pytesseract.image_to_string(p.cleaned, config="--psm 11")


def test_photographed_page_is_straightened_and_boxes_map_back():
    import cv2
    page = text_image(LINES)  # 2480 x 3508
    H, W = page.shape[:2]
    canvas = np.full((int(H * 1.2), int(W * 1.2), 3), 110, np.uint8)
    src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
    dst = np.float32([[300, 250], [W + 150, 380], [W + 260, H + 420], [180, H + 300]])
    M = cv2.getPerspectiveTransform(src, dst)
    photo = cv2.warpPerspective(page, M, (canvas.shape[1], canvas.shape[0]), dst=canvas,
                                borderMode=cv2.BORDER_TRANSPARENT)
    p = prepare(photo, assess_page(photo, 300), 300)
    assert p.dewarped
    # the first text line, located on the original page, maps into the photo and back
    pt = np.float32([[[200, 250]]])
    in_photo = cv2.perspectiveTransform(pt, M)[0, 0]
    b = Box(float(in_photo[0]), float(in_photo[1]), float(in_photo[0]) + 1, float(in_photo[1]) + 1)
    back = p.transform.to_original(p.transform.to_prepared(b))
    assert abs(back.x0 - b.x0) < 3 and abs(back.y0 - b.y0) < 3
    # straightened: text rows are horizontal again (projection profile has strong peaks)
    assert abs(p.deskew_deg) < 1.0


def _photo_on_table(page, shading=False, overhang=False):
    import cv2
    H, W = page.shape[:2]
    canvas = np.full((int(H * 1.2), int(W * 1.2), 3), 105, np.uint8)
    src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
    top = -200 if overhang else 250
    dst = np.float32([[300, 250], [W + 150, top], [W + 260, H + 420], [180, H + 300]])
    M = cv2.getPerspectiveTransform(src, dst)
    photo = cv2.warpPerspective(page, M, (canvas.shape[1], canvas.shape[0]), dst=canvas,
                                borderMode=cv2.BORDER_TRANSPARENT)
    if shading:  # light falls off towards the bottom-left corner, as in a phone photo
        yy, xx = np.mgrid[0:photo.shape[0], 0:photo.shape[1]]
        fall = 1.0 - 0.55 * ((yy / photo.shape[0]) * (1 - xx / photo.shape[1]))
        photo = (photo * fall[..., None]).clip(0, 255).astype(np.uint8)
    return photo


def test_table_background_is_not_inverted():
    from globiq_ocr.preprocess import invert_dark_regions
    photo = _photo_on_table(text_image(LINES), overhang=True)
    gray = photo.mean(axis=2).astype(np.uint8)
    out = invert_dark_regions(gray)
    assert np.array_equal(out, gray)  # plain grey table, no light text on it: nothing to invert


def test_dark_sidebar_is_never_cropped_away():
    """A sheet with a full-height dark sidebar holding text: the light part must not be taken as the page."""
    from PIL import Image, ImageDraw, ImageFont
    from globiq_ocr.preprocess import find_page_quad
    img = Image.new("L", (1241, 1754), 95)                           # table
    d = ImageDraw.Draw(img)
    sheet = [(60, 40), (1180, 80), (1150, 1720), (40, 1690)]
    d.polygon(sheet, fill=235)
    d.polygon([(60, 40), (300, 50), (290, 1700), (40, 1690)], fill=40)  # dark sidebar on the sheet
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    for i in range(12):
        d.text((80, 120 + 40 * i), f"Sidebar line {i}", fill=230, font=f)
        d.text((400, 160 + 60 * i), f"Body text line number {i}", fill=20, font=f)
    assert find_page_quad(np.array(img)) is None


def test_rotation_fill_does_not_count_as_light_print():
    import cv2
    from globiq_ocr.preprocess import invert_dark_regions
    photo = _photo_on_table(text_image(LINES), overhang=True)
    gray = photo.mean(axis=2).astype(np.uint8)
    h, w = gray.shape
    m = cv2.getRotationMatrix2D((w / 2, h / 2), 4, 1.0)
    rotated = cv2.warpAffine(gray, m, (w, h), borderValue=255)          # white wedges, as deskew adds
    valid = cv2.warpAffine(np.full_like(gray, 255), m, (w, h), flags=cv2.INTER_NEAREST, borderValue=0)
    assert np.array_equal(invert_dark_regions(rotated, valid), rotated)


def test_upside_down_page_with_unsure_orientation_check_is_turned():
    from PIL import Image
    from globiq_ocr.preprocess import detect_rotation
    g = np.array(Image.open("tests/fixtures/upside_down_low_osd_conf.png").convert("L"))
    assert detect_rotation(g) == 180
