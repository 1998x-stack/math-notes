"""Safe, dependency-free Markdown subset for editorial topic descriptions.

This deliberately handles headings, lists, tables, strong/emphasis and inline
code. It does not parse arbitrary TeX or establish mathematical correctness.
"""
from __future__ import annotations
import html
import re


def inline_markdown(text: str) -> str:
    placeholders: list[str] = []
    def keep_code(match: re.Match[str]) -> str:
        placeholders.append("<code>" + html.escape(match.group(1), quote=True) + "</code>")
        return "\ue000" + str(len(placeholders) - 1) + "\ue001"
    escaped = html.escape(re.sub(r"\x60([^\x60]+)\x60", keep_code, text), quote=True)
    escaped = re.sub(r"\*\*([^*\n]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", escaped)
    return re.sub(r"\ue000(\d+)\ue001", lambda m: placeholders[int(m.group(1))], escaped)


def render_description(source: str) -> str:
    lines = source.replace("\r\n", "\n").split("\n")
    output: list[str] = []
    index = 0
    def is_table(at: int) -> bool:
        return (at + 1 < len(lines) and lines[at].lstrip().startswith("|")
                and re.fullmatch(r"[\s|:\-]+", lines[at + 1]) is not None
                and "-" in lines[at + 1])
    while index < len(lines):
        line = lines[index].strip()
        if not line:
            index += 1
            continue
        heading = re.fullmatch(r"(#{1,6})\s+(.+)", line)
        if heading:
            level = min(5, 2 + len(heading.group(1)))
            output.append(f"<h{level}>" + inline_markdown(heading.group(2)) + f"</h{level}>")
            index += 1
            continue
        if is_table(index):
            rows = []
            while index < len(lines) and lines[index].lstrip().startswith("|"):
                row = lines[index].strip()
                if not re.fullmatch(r"[\s|:\-]+", row):
                    rows.append([inline_markdown(c.strip()) for c in row.strip("|").split("|")])
                index += 1
            if rows:
                header = rows.pop(0)
                table_head = '<thead><tr>' + "".join('<th scope="col">' + c + "</th>" for c in header) + "</tr></thead>"
                table_body = "<tbody>" + "".join("<tr>" + "".join("<td>" + c + "</td>" for c in row) + "</tr>" for row in rows) + "</tbody>"
                output.append('<div class="table-scroll editorial-table"><table>' + table_head + table_body + "</table></div>")
            continue
        match = re.match(r"^(\d+\.|[-*])\s+(.+)", line)
        if match:
            ordered = match.group(1)[0].isdigit()
            tag = "ol" if ordered else "ul"
            items = []
            while index < len(lines):
                candidate = re.match(r"^\s*(\d+\.|[-*])\s+(.+)", lines[index])
                if not candidate or candidate.group(1)[0].isdigit() != ordered:
                    break
                items.append("<li>" + inline_markdown(candidate.group(2)) + "</li>")
                index += 1
            output.append(f"<{tag}>" + "".join(items) + f"</{tag}>")
            continue
        paragraph = [line]
        index += 1
        while index < len(lines) and lines[index].strip():
            if re.match(r"^\s*(#{1,6}\s+|\d+\.\s+|[-*]\s+)", lines[index]) or is_table(index):
                break
            paragraph.append(lines[index].strip())
            index += 1
        output.append("<p>" + inline_markdown(" ".join(paragraph)) + "</p>")
    return "\n".join(output) if output else "<p>暂无内容。</p>"


def render_formula(text: str) -> str:
    """Readable original notation; never silently invent symbolic structure."""
    value = html.escape(text, quote=True)
    return f'<span class="formula-text" role="math" aria-label="{value}">{value}</span>'
