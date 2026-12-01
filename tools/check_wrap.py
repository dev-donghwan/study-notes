"""빌드된 문서를 headless Chrome으로 열어 화면에서 두 줄 이상으로 접힌 항목을 찾는다.

    python3 tools/check_wrap.py flink/resource.html [다른 문서 …] [--width 1100]

불릿(li)은 하위 목록 앞까지, 표 칸(td)은 칸 전체를 본다. 그림(SVG) · 코드 블록은 보지 않는다.
"""
import json, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

PROBE = r"""
<script>
window.addEventListener('load', () => {
  const lines = (el, nodes) => {
    if (!nodes.length) return 0;
    const r = document.createRange();
    r.setStartBefore(nodes[0]); r.setEndAfter(nodes[nodes.length - 1]);
    const h = r.getBoundingClientRect().height;
    const cs = getComputedStyle(el);
    const lh = parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.6;
    const brs = nodes.filter(n => n.nodeName === 'BR').length
              + nodes.reduce((k, n) => k + (n.querySelectorAll ? n.querySelectorAll('br').length : 0), 0);
    return Math.round(h / lh) - brs;
  };
  const out = [];
  document.querySelectorAll('.chapter li, .chapter td').forEach(el => {
    if (el.closest('pre, svg, .toc')) return;
    const own = [];
    for (const c of el.childNodes) { if (['UL', 'OL', 'PRE', 'DIV', 'TABLE'].includes(c.nodeName)) break; own.push(c); }
    if (el.tagName === 'TD' && el.querySelector('li')) return;   // 칸 안 불릿은 li 로 따로 본다
    const text = own.map(c => c.textContent).join('').replace(/\s+/g, ' ').trim();
    if (!text) return;
    if (lines(el, own) > 1) {
      const sec = el.closest('.chapter'); const h = sec && sec.querySelector('h2');
      out.push({ch: h ? h.textContent.trim() : '', text: text.slice(0, 80)});
    }
  });
  document.body.setAttribute('data-wrap', JSON.stringify(out)); document.body.setAttribute('data-vw', String(innerWidth));
});
</script>
"""


def check(page, width):
    src = (ROOT / page).read_text(encoding="utf-8")
    base = f'<base href="{(ROOT / page).parent.as_uri()}/">'
    src = src.replace("<head>", "<head>" + base, 1).replace("</body>", PROBE + "</body>", 1)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(src)
    dom = subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--window-size={width},2000",
                          "--virtual-time-budget=4000", "--dump-dom", Path(f.name).as_uri()],
                         capture_output=True, text=True).stdout
    Path(f.name).unlink()
    m = re.search(r'data-wrap="([^"]*)"', dom)
    if not m:
        raise SystemExit(f"{page}: 측정 실패")
    import html
    return json.loads(html.unescape(m.group(1)))


if __name__ == "__main__":
    args = sys.argv[1:]
    width = 1100
    if "--width" in args:
        i = args.index("--width"); width = int(args[i + 1]); del args[i:i + 2]
    total = 0
    for page in args:
        hits = check(page, width)
        total += len(hits)
        print(f"{page}: 접힌 줄 {len(hits)}건 (폭 {width}px)")
        for h in hits:
            print(f"  [{h['ch']}] {h['text']}")
    sys.exit(1 if total else 0)
