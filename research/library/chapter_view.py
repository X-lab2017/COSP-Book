"""Render a single approved chapter separately from both paginated books."""
from html import escape
from hashlib import sha256
from pathlib import Path
import json

HERE = Path(__file__).with_name("strategy")
REF = "main/editions/2026-12-27/chapter-01"
DIGEST = "79e95ad3ebd9353609f5c9026fac99752b5407f468773fe01cb26bcbe29af49a"
SOURCE = "will-ww/COSP-Foundation"
DOCUMENT = "COSP-20261227-C01"
HEADINGS = {"chapter": "h1", "section": "h2", "topic": "h3", "closing": "h2"}


def render(tag, parts, strong):
    parts = list(map(escape, parts))
    line = "　".join(parts)
    if tag in HEADINGS:
        h = HEADINGS[tag]
        return f"<{h}>{line}</{h}>"
    if tag == "link":
        num, name, focus = parts
        page = int(num.split(".")[1]) * 2
        return f'<a class="jump" href="#p{page}"><b>{num}　{name}</b><span>{focus}</span></a>'
    if tag == "guide":
        return f'<h3>{line}</h3>'
    if tag in ("note", "box"):
        topic, label, *body = parts
        css = "green" if topic == "概念" else "gold" if topic == "政策对读" else "blue"
        content = "".join(f"<p>{t}</p>" for t in body)
        return f'<aside class="{css}"><b>{topic}　{label}</b>{content}</aside>'
    if tag not in ("para", "claim", "judgement"):
        raise ValueError(tag)
    for term in strong:
        term = escape(term)
        line = line.replace(term, "<strong>"+term+"</strong>")
    return f'<p class="{tag}">{line}</p>'


def publish(out):
    source = (HERE / "c01.json").read_bytes()
    if sha256(source).hexdigest() != DIGEST:
        raise ValueError("第一章与存档不一致")
    chapter = json.loads(source)
    if [x["page"] for x in chapter] != list(range(1, 9)):
        raise ValueError("请核对单章页码")
    index, html = [], []
    for pg in chapter:
        n, rows = pg["page"], pg["rows"]
        title = "　".join(rows[0][1:])
        terms = " ".join(" ".join(row[1:]) for row in rows if row[0] not in ("guide", "link"))
        if n == 1:
            terms += " 开源通识读本 三篇九章 第一章编写基线 清洁版 "+DOCUMENT
        index.append(dict(page=n, title=title, text=terms))
        html.append(f'<article id="p{n}"><span class="num">第 {n} 页</span>')
        html.extend(render(tag, parts, pg["strong"]) for tag, *parts in rows)
        html.append("</article>")
    url = "https://raw.githubusercontent.com/"+SOURCE+"/"+REF+"/"+DOCUMENT
    repo = "https://github.com/"+SOURCE+"/tree/"+REF
    doc = (HERE / "c01.html").read_text(encoding="utf-8")
    doc = doc.replace("@@DOC@@", url).replace("@@REPO@@", repo).replace("@@BODY@@", "\n".join(html))
    if "@@" in doc or doc.count("<article ") != 8:
        raise ValueError("请核对章节模板")
    out.mkdir(parents=True, exist_ok=True)
    (out/"chapter-01.html").write_text(doc, encoding="utf-8")
    return index
