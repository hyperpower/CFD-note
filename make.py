import argparse
import shutil
import subprocess
import webbrowser

from builder.book import prepare


def check_log(path):
    log = path.read_text(encoding="utf8", errors="replace")
    for line in log.splitlines():
        if line.startswith(("Missing character:", "! ")) or "undefined references" in line or "multiply defined" in line:
            raise RuntimeError(f"{path}: {line}")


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
            webbrowser.open(output.as_uri())
