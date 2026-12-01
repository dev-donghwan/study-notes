"""빌드된 문서를 headless Chrome으로 열어 블록 사이 간격과 안쪽 여백이 모두 같은지 잰다.

    python3 tools/check_gap.py flink/resource.html [다른 문서 …]

재는 것: 장 카드 · 안쪽 상자 안에서 (1) 이웃한 블록 사이 세로 간격 (2) 첫 블록 위 · 마지막 블록 아래 · 좌우 여백.
기준값(--pad)과 다른 곳만 출력한다. 장 제목(h2) 바로 아래 한 줄 요약(lead)은 제목에 붙이는 것이라 뺀다.
"""
import html, json, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

PROBE = r"""
<script>
window.addEventListener('load', () => {
  const out = [];
  const name = el => el.tagName.toLowerCase() + (el.className ? '.' + String(el.className).split(' ')[0] : '');
  const box = el => (el.classList.contains('table-wrap') ? el.querySelector('table') : el).getBoundingClientRect();
  document.querySelectorAll('.chapter, .sub').forEach(c => {
    const pad = parseFloat(getComputedStyle(c.closest('.chapter')).getPropertyValue('--pad')) || 16;
    const kids = [...c.children].filter(k => k.getBoundingClientRect().height > 0);
    const where = (c.closest('.chapter').querySelector('h2') || {}).textContent || '';
    const inSub = c.classList.contains('sub');
    const cr = c.getBoundingClientRect(), cs = getComputedStyle(c);
    const flush = k => inSub && (k.tagName === 'H3' || k.classList.contains('table-wrap') || k.classList.contains('fig'));
    for (let i = 0; i + 1 < kids.length; i++) {
      const a = kids[i], b = kids[i + 1];
      if (b.classList.contains('lead') || flush(a) && flush(b)) continue;
      const g = Math.round(box(b).top - box(a).bottom);
      if (flush(a) && flush(b)) continue;                       // 붙여 두는 것끼리 (머리띠 · 그림 · 표)
      if (Math.abs(g - pad) > 1) out.push({where, t: `${name(a)} → ${name(b)}`, g});
    }
    kids.forEach(k => {
      if (flush(k)) return;
      const r = box(k), l = Math.round(r.left - cr.left - parseFloat(cs.borderLeftWidth));
      const isList = k.tagName === 'UL' || k.tagName === 'OL';
      if (!isList && Math.abs(l - pad) > 1) out.push({where, t: `${name(k)} 왼쪽`, g: l});
    });
    const last = kids[kids.length - 1];
    if (last && !flush(last)) {
      const g = Math.round(cr.bottom - parseFloat(cs.borderBottomWidth) - box(last).bottom);
      if (Math.abs(g - pad) > 1) out.push({where, t: `${name(last)} 아래 (마지막)`, g});
    }
  });
  document.body.setAttribute('data-gap', JSON.stringify(out));
});
</script>
"""


def check(page, width=1100):
    src = (ROOT / page).read_text(encoding="utf-8")
    base = f'<base href="{(ROOT / page).parent.as_uri()}/">'
    src = src.replace("<head>", "<head>" + base, 1).replace("</body>", PROBE + "</body>", 1)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(src)
    dom = subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--window-size={width},2000",
                          "--virtual-time-budget=4000", "--dump-dom", Path(f.name).as_uri()],
                         capture_output=True, text=True).stdout
    Path(f.name).unlink()
    m = re.search(r'data-gap="([^"]*)"', dom)
    if not m:
        raise SystemExit(f"{page}: 측정 실패")
    return json.loads(html.unescape(m.group(1)))


if __name__ == "__main__":
    total = 0
    for page in sys.argv[1:]:
        hits = check(page)
        total += len(hits)
        print(f"{page}: 기준과 다른 간격 {len(hits)}건")
        seen = {}
        for h in hits:
            seen.setdefault((h["t"], h["g"]), []).append(re.sub(r"^\d+", "", h["where"])[:18])
        for (t, g), ws in seen.items():
            print(f"  {t}: {g}px  ({len(ws)}곳, 예: {ws[0]})")
    sys.exit(1 if total else 0)
