"""Render the post from its .docx into post/index.html: python post/build.py PATH.docx

Reads the Title paragraph, the paragraph after it as the subtitle, headings, body paragraphs with bold runs, tables and
inline images; text written as [label](url) becomes a link. The .docx itself stays out of the repo, since its metadata
names its author.
"""
import html
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
WP = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
BLIP = "{http://schemas.openxmlformats.org/drawingml/2006/main}blip"
EMBED = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"
LINK = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")
REPO = "https://github.com/RollingGolem/MissedBirthday"
ALT = ("Inputs of three numbers drawn on a sphere. Dark lines mark ties between two of the three; the red points, where "
       "the network is wrong, hug those lines.")  # for images the .docx leaves undescribed
HERE = Path(__file__).parent

doc = zipfile.ZipFile(sys.argv[1])
rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(doc.read("word/_rels/document.xml.rels"))}


def image(d) -> str:
    target = rels[d.find(f".//{BLIP}").get(EMBED)]
    (HERE / Path(target).name).write_bytes(doc.read(f"word/{target}"))
    ext, info = d.find(f".//{WP}extent"), d.find(f".//{WP}docPr")
    w, h = (round(int(ext.get(k)) / 9525) for k in ("cx", "cy"))  # EMU to CSS pixels
    alt = html.escape(info.get("descr") or ALT)
    return f'<img src="{Path(target).name}" width="{w}" height="{h}" alt="{alt}">'


def inline(p, bold: bool = True) -> str:
    out = []
    for r in p.iter(f"{W}r"):
        b = r.find(f"{W}rPr/{W}b")
        strong = bold and b is not None and b.get(f"{W}val") not in ("0", "false")
        for c in r:
            if c.tag == f"{W}t" and c.text:
                t = html.escape(c.text, quote=False)
                core = t.strip()
                out.append(t.replace(core, f"<strong>{core}</strong>", 1) if strong and core else t)
            elif c.tag == f"{W}br":
                out.append("<br>")
            elif c.tag == f"{W}drawing":
                out.append(image(c))
    s = "".join(out).replace("</strong><strong>", "")
    s = re.sub(r"^(?:\s|<br>)+|(?:\s|<br>)+$", "", s)
    return LINK.sub(r'<a href="\2">\1</a>', s)


def table(t) -> str:
    rows = []
    for i, tr in enumerate(t.iter(f"{W}tr")):
        cells = [" ".join(filter(None, (inline(p) for p in tc.iter(f"{W}p")))) for tc in tr.iter(f"{W}tc")]
        if i == 0:
            rows.append("<thead><tr>" + "".join(f'<th scope="col">{c}</th>' for c in cells) + "</tr></thead><tbody>")
        else:
            rows.append(f'<tr><th scope="row">{cells[0]}</th>' + "".join(f"<td>{c}</td>" for c in cells[1:]) + "</tr>")
    return '<div class="table"><table>' + "".join(rows) + "</tbody></table></div>"


title = subtitle = None
parts = []
for el in ET.fromstring(doc.read("word/document.xml")).find(f"{W}body"):
    if el.tag == f"{W}tbl":
        parts.append(table(el))
        continue
    if el.tag != f"{W}p":
        continue
    st = el.find(f"{W}pPr/{W}pStyle")
    style = st.get(f"{W}val") if st is not None else ""
    heading = style == "Title" or style.startswith("Heading")
    s = inline(el, bold=not heading)
    if not s:
        continue
    if style == "Title":
        title = s
    elif title and subtitle is None and not parts:
        subtitle = s
    elif heading:
        parts.append(f"<h2>{s}</h2>")
    elif s.startswith("<img") and s.endswith(">") and s.count("<") == 1:
        parts.append(f"<figure>{s}</figure>")
    else:
        parts.append(f"<p>{s}</p>")

plain = lambda s: html.escape(html.unescape(re.sub(r"<[^>]+>", "", s)))
page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{plain(title)}</title>
<meta name="description" content="{plain(subtitle)}">
<meta property="og:title" content="{plain(title)}">
<meta property="og:description" content="{plain(subtitle)}">
<link rel="icon" href="data:,">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header>
<h1>{title}</h1>
<p class="subtitle">{subtitle}</p>
</header>
<main>
{chr(10).join(parts)}
</main>
<footer>
<p>The code, raw outputs and steps to reproduce every number: <a href="{REPO}">RollingGolem/MissedBirthday</a>.</p>
</footer>
</body>
</html>
"""
(HERE / "index.html").write_text(page, encoding="utf-8", newline="\n")
print(f"post/index.html: {len(parts)} blocks, title {plain(title)!r}")
