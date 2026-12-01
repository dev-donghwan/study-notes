"""빌드된 문서를 headless Chrome으로 찍어 장마다 한 장씩 PNG로 나눠 저장한다. 그림 겹침 · 넘침 · 간격을 눈으로 볼 때 쓴다.

    python3 tools/shot.py flink/resource.html            # /tmp/shot-resource/c1.png, c2.png …
    python3 tools/shot.py flink/resource.html --figs     # 그림만 모아 한 장씩 (글자를 크게 볼 때)

긴 장은 1600px 높이로 잘라 c3-1.png, c3-2.png 로 나눈다.
"""
import html, json, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
W, TILE = 1100, 1600

PROBE = """
<script>
window.addEventListener('load', () => {
  const r = [...document.querySelectorAll('section.chapter')].map(s => {
    const b = s.getBoundingClientRect(); return [Math.floor(b.top + scrollY), Math.ceil(b.height)]; });
  document.body.setAttribute('data-ch', JSON.stringify(r));
  document.body.setAttribute('data-h', String(document.documentElement.scrollHeight));
});
</script>
"""


def chrome(*args):
    return subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=4000", *args],
                          capture_output=True, text=True).stdout


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    figs = "--figs" in sys.argv
    page = args[0]
    src = (ROOT / page).read_text(encoding="utf-8")
    base = f'<base href="{(ROOT / page).parent.as_uri()}/">'
    if figs:   # 그림만 뽑아 본문 폭 그대로 늘어놓는다
        found = re.findall(r'<div class="fig">.*?</svg></div>', src, re.S)
        head = src[:src.index("</head>")]
        src = head + '</head><body><main style="max-width:780px;margin:0 auto;padding:16px">' + "".join(
            f'<section class="chapter" style="padding:16px">{f}</section>' for f in found) + "</main></body></html>"
    src = src.replace("<head>", "<head>" + base, 1).replace("</body>", PROBE + "</body>", 1)
    out = Path(tempfile.gettempdir()) / f"shot-{Path(page).parent.name}-{Path(page).stem}{'-figs' if figs else ''}"
    out.mkdir(exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(src)
    url = Path(f.name).as_uri()
    dom = chrome(f"--window-size={W},2000", "--dump-dom", url)
    chapters = json.loads(html.unescape(re.search(r'data-ch="([^"]*)"', dom).group(1)))
    height = int(re.search(r'data-h="(\d+)"', dom).group(1))
    full = out / "_full.png"
    chrome(f"--window-size={W},{height}", f"--screenshot={full}", url)
    Path(f.name).unlink()
    made = []
    for n, (top, h) in enumerate(chapters, 1):
        parts = max(1, -(-h // TILE))
        for k in range(parts):
            y, hh = top + k * TILE, min(TILE, h - k * TILE)
            name = out / (f"c{n}.png" if parts == 1 else f"c{n}-{k + 1}.png")
            subprocess.run(["sips", "-c", str(hh + 24), str(W), "--cropOffset", str(max(0, y - 12)), "0", str(full), "--out", str(name)],
                           capture_output=True)
            made.append(name)
    full.unlink()
    print(f"{page}: {len(made)}장 → {out}")
    for m in made:
        print("  " + str(m))


if __name__ == "__main__":
    main()
