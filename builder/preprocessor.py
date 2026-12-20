"""Read \pyfigure commands, respecting nested braces and literal examples."""
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Figure:
    script: str
    caption: str
    label: str
    function: str = "draw"


TOKEN = re.compile(
    r"\\begin\{(verbatim\*?|lstlisting|minted)\}.*?\\end\{\1\}"
    r"|\\verb\*?(.).*?\2|%[^\n]*|\\\\|\\%|\\pyfigure\b", re.S
)


def group(text, pos):
    while pos < len(text) and text[pos].isspace():
        pos += 1
    if not text.startswith("{", pos):
        raise ValueError(f"Expected a braced argument at offset {pos}")
    depth = 1
    i = pos + 1
    while i < len(text):
        if text[i] == "\\":
            i += 2
            continue
        if text[i] == "%":
            i = text.find("\n", i)
            if i < 0:
                break
        elif text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if not depth:
                return text[pos + 1:i], i + 1
        i += 1
    raise ValueError(f"Unclosed argument at offset {pos}")


def render(text, emit):
    parts = []
    pos = 0
    while match := TOKEN.search(text, pos):
        parts.append(text[pos:match.start()])
        pos = match.end()
        if match[0] != r"\pyfigure":
            parts.append(match[0])
            continue
        option = re.match(r"\s*\[\s*function\s*=\s*([a-zA-Z_]\w*)\s*\]", text[pos:])
        if option:
            pos += option.end()
        script, pos = group(text, pos)
        caption, pos = group(text, pos)
        label, pos = group(text, pos)
        parts.append(emit(Figure(script, caption, label, option[1] if option else "draw")))
    return "".join(parts) + text[pos:]
