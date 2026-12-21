from pathlib import Path
import re
import runpy
import shutil
import tomllib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from plotting import PlotContext
from plotting.layout import PdfLayout
from .preprocessor import render

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf8")


def draw(ctx, script, function):
    style = ROOT / "config" / "plotting" / f"{ctx.target}.mplstyle"
    with plt.style.context(style, after_reset=True):
        try:
            ctx.output.unlink(missing_ok=True)
            runpy.run_path(str(script))[function](ctx)
            if not ctx.output.is_file():
                raise ValueError(f"{script}:{function} did not call ctx.save()")
        finally:
            plt.close("all")


def prepare(target):
    book = tomllib.loads((ROOT / "contents.toml").read_text(encoding="utf8"))
    pdf_layout = PdfLayout.load(ROOT / "config" / "pdf_layout.toml")
    templates = ROOT / "templates" / target
    base = ROOT / "build" / target
    source = base / "source"
    if target == "pdf":
        source.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(templates / "zhbook.cls", source / "zhbook.cls")
    assets = source if target == "pdf" else base / "site"
    extension = "pdf" if target == "pdf" else "svg"
    figure = (templates / "figure.tex").read_text(encoding="utf8")
    body = []
    images = {}

    def emit(spec):
        script = (article / spec.script).resolve()
        if not script.is_relative_to(article) or script.suffix != ".py":
            raise ValueError(f"Invalid script {script}")
        name = script.relative_to(article).with_suffix("").as_posix()
        path = f"{key}/{name}-{spec.function}.{extension}"
        if not re.fullmatch(r"[\w./-]+", path):
            raise ValueError(path)
        if path not in images:
            ctx = PlotContext(target, assets / path, pdf_layout, height)
            draw(ctx, script, spec.function)
            images[path] = ctx.managed_width_mm
        width = (f"{images[path]:.6f}mm" if target == "pdf" and images[path] is not None
                 else f"{pdf_layout.figure['width_fraction']}\\linewidth")
        return (figure.replace("@PATH@", path)
                .replace("@HEIGHT@", str(height))
                .replace("@WIDTH@", width)
                .replace("@PLACEMENT@", "H" if fixed else "htbp")
                .replace("@CAPTION@", spec.caption)
                .replace("@LABEL@", spec.label))

    for chapter in book["chapter"]:
        chapter_title = chapter["title"]
        if target == "web":
            chapter_title = re.sub(r"[^\x00-\x7f]+", r"\\webtext{\g<0>}", chapter_title)
        body.append(r"\chapter{" + chapter_title + "}")
        for slug in chapter["articles"]:
            key = chapter["id"] + "/" + slug
            article = CONTENT / key
            layout = article / "layout.toml"
            settings = tomllib.loads(layout.read_text(encoding="utf8")) if layout.exists() else {}
            fixed = settings.get("pdf", {}).get("fixed", False)
            height = settings.get("pdf", {}).get("max_height", pdf_layout.figure["max_height_fraction"])
            if not 0 < height <= 1:
                raise ValueError(f"Invalid PDF max_height in {layout}")
            text = (article / "index.tex").read_text(encoding="utf8")
            rendered = render(text, emit)
            if target == "web":
                # Preserve Unicode runs that TeX4ht's legacy text fonts would drop.
                rendered = re.sub(r"[^\x00-\x7f]+", r"\\webtext{\g<0>}", rendered)
            write(source / key / "index.tex", rendered)
            body.append(r"\input{" + key + "/index.tex}")
            if target == "pdf":
                body.append(r"\FloatBarrier")
    body.append((CONTENT / "references.tex").read_text(encoding="utf8"))
    main = (templates / "main.tex").read_text(encoding="utf8")
    if target == "pdf":
        for key, value in pdf_layout.page.items():
            main = main.replace("@PAGE_" + key.upper() + "@", str(value))
    write(source / ("main.tex" if target == "pdf" else "index.tex"), main.replace("@TITLE@", book["title"]).replace("@BODY@", "\n".join(body)))
    print(f"{target}: {len(images)} figures", flush=True)
    return source
