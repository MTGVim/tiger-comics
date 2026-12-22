"""외부 파일 없이 열리는 HTML 한 장을 만든다. 작업실과 심화편이 함께 쓴다."""

from html import escape
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def write_page(output, title, sections, css):
    """sections는 (영문 이름, 제목, HTML) 목록이다. 기존 파일은 덮어쓰지 않는다."""
    output = Path(output).absolute()
    if output.suffix.lower() != ".html":
        raise ValueError(f"HTML 파일 경로를 지정하세요. {output}")
    styles = "".join((ASSETS / name).read_text(encoding="utf-8") for name in ("page.css", css))
    nav = "".join(f'<a href="#{key}">{escape(name)}</a>' for key, name, _ in sections)
    body = "".join(
        f'<section id="{key}"><h2>{escape(name)}</h2>{html}</section>' for key, name, html in sections
    )
    with output.open("x", encoding="utf-8") as out:
        out.write(
            '<!doctype html><html lang="ko"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{escape(title)}</title><style>{styles}</style>"
            f"<main><h1>{escape(title)}</h1><nav>{nav}</nav>{body}</main></html>"
        )
    return output
