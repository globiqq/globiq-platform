from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Box:
    x0: float
    y0: float
    x1: float
    y1: float

    @property
    def width(self) -> float:
        return max(0.0, self.x1 - self.x0)

    @property
    def height(self) -> float:
        return max(0.0, self.y1 - self.y0)

    @property
    def area(self) -> float:
        return self.width * self.height

    @property
    def center(self) -> tuple[float, float]:
        return ((self.x0 + self.x1) / 2, (self.y0 + self.y1) / 2)

    def intersection(self, other: "Box") -> float:
        w = min(self.x1, other.x1) - max(self.x0, other.x0)
        h = min(self.y1, other.y1) - max(self.y0, other.y0)
        return w * h if w > 0 and h > 0 else 0.0

    def iou(self, other: "Box") -> float:
        inter = self.intersection(other)
        union = self.area + other.area - inter
        return inter / union if union > 0 else 0.0

    def coverage_by(self, other: "Box") -> float:
        """Share of this box's area covered by `other`."""
        return self.intersection(other) / self.area if self.area > 0 else 0.0

    @staticmethod
    def union_of(boxes: list["Box"]) -> "Box":
        return Box(min(b.x0 for b in boxes), min(b.y0 for b in boxes),
                   max(b.x1 for b in boxes), max(b.y1 for b in boxes))


@dataclass
class Word:
    text: str
    box: Box
    conf: float | None  # engine score 0-100; None for PDF text-layer words


@dataclass
class Line:
    words: list[Word]
    page: int
    box: Box = field(init=False)

    def __post_init__(self) -> None:
        self.words = sorted(self.words, key=lambda w: w.box.x0)
        self.box = Box.union_of([w.box for w in self.words])

    @property
    def text(self) -> str:
        return " ".join(w.text for w in self.words)
