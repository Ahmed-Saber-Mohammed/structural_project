"""Build docs/Beginner_Guide_EN_AR.pdf (needs Google Chrome).

usage: uv run python docs/guide/build.py
"""
import base64
import io
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIGS = ROOT / "results/figures"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
sys.path.insert(0, str(HERE))
from content import PAGES  # noqa: E402

LATIN = re.compile(r"(<[^>]*>|&\w+;)|([A-Za-z0-9α√][A-Za-z0-9α√Å°%.,:/_+−×²=\-– ]*[A-Za-z0-9αÅ°%²]|[A-Za-z0-9])")


def rtl(text: str) -> str:
    """Keep English words and numbers left-to-right inside Arabic text."""
    return LATIN.sub(lambda m: m[1] or f'<bdi dir="ltr">{m[2]}</bdi>', text)


def image(path: Path) -> str:
    im = Image.open(path).convert("RGB")
    box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
    buf = io.BytesIO()
    im.crop(box).save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def page(i: int, p: dict) -> str:
    if p.get("cover"):
        return f'<section class="page cover">{p["html"]}</section>'
    both = "".join(f'<div class="pair"><div class="en">{en}</div><div class="ar" dir="rtl" lang="ar">{rtl(ar)}</div></div>'
                   for en, ar in p["text"])
    return (f'<section class="page" style="--c:{p["color"]};--t:{p["tint"]}"><header><b>{i}</b><h1>{p["en"]}</h1>'
            f'<h1 class="arh" dir="rtl" lang="ar">{rtl(p["ar"])}</h1></header>'
            f'<div class="body"><div class="visual">{p["visual"]}</div>{both}{p.get("after", "")}</div>'
            f'<footer><span>Protein structures: a beginner\'s guide</span><span>{i + 1}</span>'
            f'<span dir="rtl">بنية البروتين: دليل المبتدئين</span></footer></section>')


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        subprocess.run([sys.executable, HERE / "domains.py", tmp], check=True, capture_output=True)
        html = (HERE / "style.html").read_text() + "".join(page(i, p) for i, p in enumerate(PAGES))
        html = re.sub(r"AR\{(.*?)\}AR", lambda m: rtl(m[1]), html, flags=re.S)
        html = re.sub(r"(?<=\d) (?=Å)", "&nbsp;", html)
        html = re.sub(r"\{\{img:([\w.]+)\}\}",
                      lambda m: image((tmp if (tmp / m[1]).exists() else FIGS) / m[1]), html)
        (tmp / "guide.html").write_text(html)
        out = ROOT / "docs/Beginner_Guide_EN_AR.pdf"
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={tmp / 'profile'}", f"--print-to-pdf={out}",
                        (tmp / "guide.html").as_uri()], check=True, capture_output=True, timeout=90)
        print(out, f"{out.stat().st_size / 1e6:.1f} MB,", len(PAGES), "pages expected")


if __name__ == "__main__":
    main()
