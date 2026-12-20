import argparse
import os
from pathlib import Path
import shutil
import subprocess
import webbrowser

from builder.book import prepare


def check_log(path):
    log = path.read_text(encoding="utf8", errors="replace")
    for line in log.splitlines():
        if line.startswith(("Missing character:", "! ")) or "undefined references" in line or "multiply defined" in line:
            raise RuntimeError(f"{path}: {line}")


def open_pdf(path):
    candidates = [os.environ.get("SUMATRA_PDF"), shutil.which("SumatraPDF.exe")]
    for root in (os.environ.get("LOCALAPPDATA"), str(Path.home() / "AppData" / "Local"),
                 os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)")):
        if root:
            candidates.append(str(Path(root) / "SumatraPDF" / "SumatraPDF.exe"))
    viewer = next((Path(p) for p in candidates if p and Path(p).is_file()), None)
    if viewer is None:
        raise FileNotFoundError("SumatraPDF.exe not found; set SUMATRA_PDF to its full path")
    subprocess.Popen([str(viewer), str(path)])


def build(target):
    source = prepare(target)
    if target == "pdf":
        subprocess.run(["latexmk", "-xelatex", "-interaction=nonstopmode", "-halt-on-error",
                        "-file-line-error", "main.tex"], cwd=source, check=True)
        check_log(source / "main.log")
        return shutil.copyfile(source / "main.pdf", source.parent / "CFD-note.pdf")
    from builder.web import publish
    subprocess.run(["make4ht", "-x", "-u", "index.tex", "mathjax,2"],
                   cwd=source, check=True)
    check_log(source / "index.log")
    return publish(source)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("target", nargs="?", choices=["pdf", "web", "all"], default="all")
    parser.add_argument("--open", action="store_true")
    args = parser.parse_args()
    for name in (["pdf", "web"] if args.target == "all" else [args.target]):
        output = build(name)
        print(output)
        if args.open:
            if name == "pdf":
                open_pdf(output)
            else:
                webbrowser.open(output.as_uri())
