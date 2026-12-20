"""Public drawing interface for article scripts."""
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PlotContext:
    target: str
    output: Path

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
        fig.savefig(self.output, format=self.format, **kwargs)
