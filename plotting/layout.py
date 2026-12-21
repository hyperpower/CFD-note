"""Shared physical dimensions for PDF pages and managed figures."""
from dataclasses import dataclass
from pathlib import Path
import math
import tomllib


@dataclass(frozen=True)
class PdfLayout:
    page: dict
    figure: dict

    @classmethod
    def load(cls, path: Path):
        data = tomllib.loads(path.read_text(encoding="utf8"))
        layout = cls(data["page"], data["figure"])
        if layout.body_width_mm <= 0 or layout.body_height_mm <= 0:
            raise ValueError("PDF page margins leave no text area")
        if layout.page["body_font_pt"] not in (10, 11, 12):
            raise ValueError("ctexbook supports 10, 11, or 12 pt base size")
        for key in ("width_fraction", "max_height_fraction", "square_width_fraction"):
            if not 0 < layout.figure[key] <= 1:
                raise ValueError(f"Invalid figure {key}")
        for key in ("axis_label_pt", "tick_label_pt", "annotation_pt"):
            if not math.isfinite(layout.figure["text"][key]) or layout.figure["text"][key] <= 0:
                raise ValueError(f"Invalid figure text {key}")
        return layout

    @property
    def body_width_mm(self):
        return self.page["width_mm"] - self.page["margin_left_mm"] - self.page["margin_right_mm"]

    @property
    def body_height_mm(self):
        return self.page["height_mm"] - self.page["margin_top_mm"] - self.page["margin_bottom_mm"]

    def figure_size_mm(self, aspect=1.0, width_fraction=None, max_height_fraction=None):
        if not math.isfinite(aspect) or aspect <= 0:
            raise ValueError("Figure aspect must be positive (width / height)")
        width_fraction = self.figure["square_width_fraction"] if width_fraction is None else width_fraction
        max_height_fraction = self.figure["max_height_fraction"] if max_height_fraction is None else max_height_fraction
        if not 0 < width_fraction <= 1 or not 0 < max_height_fraction <= 1:
            raise ValueError("Figure width and height fractions must be in (0, 1]")
        width = min(self.body_width_mm * width_fraction,
                    self.body_height_mm * max_height_fraction * aspect)
        return width, width / aspect
