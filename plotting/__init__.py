"""Public drawing interface for article scripts."""
from dataclasses import dataclass, field
from pathlib import Path
from .layout import PdfLayout


@dataclass
class PlotContext:
    target: str
    output: Path
    pdf_layout: PdfLayout | None = None
    max_height_fraction: float | None = None
    managed_width_mm: float | None = field(default=None, init=False)

    def subplots(self, *, kind="square", aspect=1.0, **kwargs):
        """Create a figure at its PDF output size; aspect is width / height."""
        import matplotlib.pyplot as plt
        if kind != "square":
            raise ValueError(f"Unknown managed figure kind: {kind}")
        if self.target == "pdf":
            if self.pdf_layout is None:
                raise ValueError("PDF layout is required for managed figures")
            width, height = self.pdf_layout.figure_size_mm(
                aspect=aspect, max_height_fraction=self.max_height_fraction)
            self.managed_width_mm = width
            kwargs["figsize"] = (width / 25.4, height / 25.4)
            text = self.pdf_layout.figure["text"]
            plt.rcParams.update({"axes.labelsize": text["axis_label_pt"],
                                 "xtick.labelsize": text["tick_label_pt"],
                                 "ytick.labelsize": text["tick_label_pt"]})
        else:
            kwargs.setdefault("figsize", (5.6, 5.0))
        return plt.subplots(**kwargs)

    def text_size(self, role, default):
        """Return a configured PDF text size, retaining web-specific defaults."""
        if self.target == "pdf" and self.pdf_layout is not None:
            return self.pdf_layout.figure["text"][role + "_pt"]
        return default

    @property
    def format(self):
        return self.output.suffix[1:]

    def save(self, fig, **kwargs):
        # Drawing scripts may select a Latin serif font. Select a CJK-capable
        # font for labels containing Chinese while preserving their other style.
        import re
        import shutil
        import subprocess
        from matplotlib import font_manager
        from matplotlib.text import Text

        chinese = [text for text in fig.findobj(match=Text)
                   if re.search(r"[\u3400-\u9fff]", text.get_text())]
        if chinese:
            candidates = {entry.name for entry in font_manager.fontManager.ttflist}
            font_name = next((name for name in ("Microsoft YaHei", "SimHei", "Noto Sans CJK SC")
                              if name in candidates), None)
            if font_name:
                for text in chinese:
                    text.set_fontfamily([font_name, "DejaVu Sans"])
            elif shutil.which("kpsewhich"):
                font_path = subprocess.check_output(["kpsewhich", "FandolSong-Regular.otf"], text=True).strip()
                if not font_path:
                    raise RuntimeError("未找到中文字体，请安装 Fandol 或中文系统字体。")
                for text in chinese:
                    text.set_fontproperties(font_manager.FontProperties(fname=font_path, size=text.get_fontsize()))
            else:
                raise RuntimeError("未找到中文字体，请安装中文系统字体。")
        self.output.parent.mkdir(parents=True, exist_ok=True)
        if self.target == "pdf" and self.managed_width_mm is not None:
            # Override the global tight crop: the declared canvas is the output size.
            kwargs.setdefault("bbox_inches", fig.bbox_inches)
        # PGF delegates math layout to XeLaTeX, using the same OpenType
        # math font as the document.
        import tempfile
        import matplotlib as mpl

        font_path = (Path(__file__).resolve().parents[1] / "fonts").as_posix() + "/"
        preamble = (
            r"\usepackage{xeCJK}\usepackage{unicode-math}"
            + r"\setmainfont{NotoSerifSC-Regular.ttf}[Path=" + font_path + "]"
            + r"\setCJKmainfont{NotoSerifSC-Regular.ttf}[Path=" + font_path + "]"
            + r"\setmathfont{latinmodern-math.otf}"
        )
        with mpl.rc_context({"pgf.texsystem": "xelatex", "pgf.rcfonts": False,
                             "pgf.preamble": preamble}):
            if self.format == "svg":
                with tempfile.TemporaryDirectory() as directory:
                    pdf = Path(directory) / "figure.pdf"
                    fig.savefig(pdf, format="pdf", backend="pgf", **kwargs)
                    subprocess.run(["pdftocairo", "-svg", str(pdf), str(self.output)], check=True)
            else:
                fig.savefig(self.output, format=self.format, backend="pgf", **kwargs)
