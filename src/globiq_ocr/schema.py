"""Output model (spec section 8). Field names are proposals to agree with the comparison workstream."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

SCHEMA_VERSION = "globiq-ocr-0.1"
State = Literal["extracted", "ambiguous", "unreadable", "not_present", "not_applicable", "not_processed"]


class BoxOut(BaseModel):
    px: list[float] = Field(min_length=4, max_length=4)   # x0, y0, x1, y1 in uploaded-page pixels
    rel: list[float] = Field(min_length=4, max_length=4)  # same, as fractions of page width/height


class Evidence(BaseModel):
    page: int
    box: BoxOut
    source: Literal["ocr", "text_layer"]
    pass_id: str


class Score(BaseModel):
    engine: str
    value: float
    kind: str


class Normalized(BaseModel):
    value: float | str | None
    unit: str | None
    method: str


class Alternative(BaseModel):
    raw_text: str
    reason: str
    evidence: list[Evidence] = []


class FieldOut(BaseModel):
    name: str
    level: str
    row_ref: int | None = None
    state: State
    reasons: list[str] = []
    raw_text: str | None = None
    label_text: str | None = None
    normalized: Normalized | None = None
    alternatives: list[Alternative] = []
    evidence: list[Evidence] = []
    score: Score | None = None


class PartyOut(BaseModel):
    role: str
    raw_text: str
    label_text: str | None
    evidence: list[Evidence]


class WordOut(BaseModel):
    text: str
    box: BoxOut
    score: float | None


class LineOut(BaseModel):
    id: str
    page: int
    text: str
    box: BoxOut
    words: list[WordOut]


class QualityOut(BaseModel):
    sharpness: float
    contrast: float
    effective_dpi: float
    skew_deg: float
    edge_cut: bool
    blank: bool
    occlusions: list[BoxOut]


class PageOut(BaseModel):
    index: int
    width: int
    height: int
    dpi: int
    dpi_source: str
    exif_rotation: int
    route: Literal["ocr", "text_layer", "none"]
    rotation_applied: int = 0
    deskew_deg: float = 0.0
    status: Literal["processed", "not_processed"]
    reason: str | None = None
    quality: QualityOut | None = None
    issues: list[str] = []
    lines: list[LineOut] = []


class CellOut(BaseModel):
    raw_text: str
    box: BoxOut


class RowOut(BaseModel):
    index: int
    role: str
    page: int
    cells: dict[str, CellOut]


class TableOut(BaseModel):
    id: str
    pages: list[int]
    header: list[dict]
    rows: list[RowOut]


class TypeOut(BaseModel):
    value: str | None
    method: str
    evidence: str | None


class InputOut(BaseModel):
    file_name: str
    sha256: str | None
    n_bytes: int
    format: str | None
    n_pages: int
    caller_metadata: dict = {}


class RunOut(BaseModel):
    component_version: str
    engine: str
    engine_version: str
    model_sha256: str
    config_sha256: str
    started_at: str
    duration_s: float


class DocumentResult(BaseModel):
    schema_version: str = SCHEMA_VERSION
    status: Literal["processed", "partial", "rejected"]
    reason: str | None = None
    input: InputOut
    run: RunOut
    type: TypeOut
    pages: list[PageOut] = []
    reading_order: list[str] = []
    tables: list[TableOut] = []
    fields: list[FieldOut] = []
    parties: list[PartyOut] = []
    uncertainties: list[str] = []
    business_authority: Literal["none"] = "none"
    external_effect: Literal["none"] = "none"
