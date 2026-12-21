import ast
from collections import Counter
import re
import tomllib
import unittest
from pathlib import Path

from builder.preprocessor import Figure, render
from plotting.layout import PdfLayout

ROOT = Path(__file__).resolve().parents[1]


class PdfLayoutTests(unittest.TestCase):
    def test_figure_respects_width_and_height_limits(self):
        layout = PdfLayout.load(ROOT / "config" / "pdf_layout.toml")
        self.assertAlmostEqual(layout.body_width_mm, 160)
        self.assertAlmostEqual(layout.body_height_mm, 247)
        self.assertEqual(layout.figure_size_mm(), (104, 104))
        width, height = layout.figure_size_mm(aspect=1, max_height_fraction=0.30)
        self.assertAlmostEqual(width, 74.1)
        self.assertAlmostEqual(height, 74.1)
        with self.assertRaises(ValueError):
            layout.figure_size_mm(aspect=0)


class PreprocessorTests(unittest.TestCase):
    def test_nested_caption_and_named_function(self):
        items = []
        source = r"""\pyfigure[function=detail]{figures/a.py}
        {Cell $\frac{x_{i}}{2}$}{fig:a}"""
        output = render(source, lambda spec: items.append(spec) or "image")
        self.assertEqual(output, "image")
        self.assertEqual(items, [Figure("figures/a.py", r"Cell $\frac{x_{i}}{2}$", "fig:a", "detail")])

    def test_ignore_literals_and_comments(self):
        source = r"""% \pyfigure{a.py}{}{}
\verb|\pyfigure|
\begin{verbatim}
\pyfigure{a.py}{sample}{id}
\end{verbatim}"""
        self.assertEqual(render(source, self.fail), source)

    def test_bad_syntax(self):
        with self.assertRaises(ValueError):
            render(r"\pyfigure{a.py}{caption}", self.fail)

    def test_manifest_and_references(self):
        manifest = tomllib.loads((ROOT / "contents.toml").read_text(encoding="utf8"))
        root = ROOT / "content"
        articles = [root / c["id"] / slug / "index.tex"
                    for c in manifest["chapter"] for slug in c["articles"]]
        self.assertCountEqual(articles, root.glob("*/*/index.tex"))
        text = (root / "references.tex").read_text(encoding="utf8")
        for article in articles:
            def validate(spec):
                path = article.parent / spec.script
                funcs = {n.name for n in ast.parse(path.read_text(encoding="utf8")).body
                         if isinstance(n, ast.FunctionDef)}
                self.assertIn(spec.function, funcs, path)
                return r"\label{" + spec.label + "}"

            text += render(article.read_text(encoding="utf8"), validate)
        labels = Counter(re.findall(r"\\(?:label|bibitem)\{([^}]+)\}", text))
        self.assertFalse([k for k, n in labels.items() if n > 1])
        refs = set(re.findall(r"\\(?:eqfullref|eqref|ref|cite)\{([^}]+)\}", text))
        self.assertFalse(refs.difference(labels))
