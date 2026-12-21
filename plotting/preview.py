"""Standalone PDF previews using the same drawing settings as the book."""
import argparse
import ast
from pathlib import Path
import tomllib

from builder.book import ROOT, draw
from plotting import PlotContext
from plotting.layout import PdfLayout


def drawing_functions(script):
    tree = ast.parse(script.read_text(encoding="utf8"), filename=str(script))
    return [node.name for node in tree.body
            if isinstance(node, ast.FunctionDef)
            and len(node.args.args) == 1 and node.args.args[0].arg == "ctx"
            and not node.args.posonlyargs and not node.args.kwonlyargs]


def main(filename):
    script = Path(filename).resolve()
    functions = drawing_functions(script)
    parser = argparse.ArgumentParser(description="Preview drawings using the PDF book style")
    parser.add_argument("--function", choices=functions, help="drawing function to preview")
    parser.add_argument("--all", action="store_true", help="preview all drawing functions")
    parser.add_argument("--list", action="store_true", help="list drawing functions")
    parser.add_argument("--no-open", action="store_true", help="generate PDFs without opening them")
    args = parser.parse_args()
    if args.list:
        print("\n".join(functions))
        return
    if args.all and args.function:
        parser.error("--all and --function cannot be used together")
    if not functions:
        parser.error("No drawing functions accepting ctx were found")
    selected = functions if args.all else [args.function or ("draw" if "draw" in functions else functions[0])]
    layout = PdfLayout.load(ROOT / "config" / "pdf_layout.toml")
    article_layout = script.parent.parent / "layout.toml"
    settings = tomllib.loads(article_layout.read_text(encoding="utf8")) if article_layout.exists() else {}
    max_height = settings.get("pdf", {}).get("max_height", layout.figure["max_height_fraction"])
    relative = script.relative_to(ROOT / "content").with_suffix("")
    for function in selected:
        output = ROOT / "build" / "preview" / relative.parent / f"{relative.name}-{function}.pdf"
        ctx = PlotContext("pdf", output, layout, max_height)
        draw(ctx, script, function)
        print(output, flush=True)
        if not args.no_open:
            from make import open_pdf
            open_pdf(output)
    if len(functions) > 1 and not args.all and not args.function:
        print("Other drawings: use --list, --function NAME, or --all", flush=True)
