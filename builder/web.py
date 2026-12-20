"""Turn TeX4ht chapters into a linked static site with MathJax equations."""
import re
from collections import Counter
from pathlib import Path
from shutil import copyfile

from bs4 import BeautifulSoup

from .book import ROOT


def publish(source: Path):
    site = source.parent / "site"
    site.mkdir(exist_ok=True)
    home = "index.html"
    pages = {}
    pending = [home]
    while pending:
        filename = pending.pop()
        html = (source / filename).read_text(encoding="utf8")
        page = BeautifulSoup(html, "html.parser")
        pages[filename] = page
        for link in page.select("a[href]"):
            file = link["href"].partition("#")[0]
            if re.fullmatch(r"index\w+\.html", file) and file not in pages and file not in pending:
                pending.append(file)

    for filename, page in pages.items():
        page.head.append(page.new_tag("link", rel="stylesheet", href="book.css"))
        for block in page.select(".crosslinks"):
            nav = page.new_tag("nav")
            for text, name in [("up", "CFD-note"), ("prev", "← Previous"), ("next", "Next →")]:
                link = block.find("a", string=text)
                if link:
                    if text == "up":
                        link["href"] = home
                    link.string = name
                    nav.append(link)
            block.replace_with(nav)
        if chapter := re.fullmatch(r"indexch(\d+)\.html", filename):
            # MathJax resets its counter per HTML page. Match LaTeX chapter numbering.
            for i, eq in enumerate(page.select(".mathjax-equation"), 1):
                tag = rf"\tag{{{chapter[1]}.{i}}}"
                eq.string = eq.get_text().replace(r"\end{equation}", tag + r"\end{equation}")
        for img in page.select("img[src]"):
            if not (site / img["src"]).is_file():
                raise FileNotFoundError(img["src"])
            caption = img.find_parent("figure")
            if caption and caption.figcaption:
                img["alt"] = caption.figcaption.get_text(strip=True)
        for link in page.select("a[href]"):
            dest, _, anchor = link["href"].partition("#")
            if ":" in dest:
                continue
            if dest and dest not in pages:
                raise ValueError(f"Missing page {dest}")
            if anchor and not pages[dest or filename].find(id=anchor):
                raise ValueError(f"{filename}: unresolved link {link['href']}")
        (site / filename).write_text(str(page), encoding="utf8")

    def han(text):
        return Counter(re.findall(r"[\u3400-\u9fff]", text))

    # Check body text separately from the repeated table of contents.
    body = "".join(p.get_text() for p in pages.values() if p.select_one(".chapterHead"))
    main = (source / "index.tex").read_text(encoding="utf8")
    articles = re.findall(r"\\input\{([^}]+)\}", main)
    expected = "".join((source / name).read_text(encoding="utf8") for name in articles)
    if han(expected) - han(body):
        raise ValueError("Missing Chinese characters in HTML chapters")
    copyfile(source / "index.css", site / "index.css")
    copyfile(ROOT / "templates/web/book.css", site / "book.css")
    return site / home
