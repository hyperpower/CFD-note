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
        self.output.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(self.output, format=self.format, **kwargs)
