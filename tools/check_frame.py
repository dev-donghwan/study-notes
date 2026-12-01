"""빌드된 문서의 장이 STYLE.md '장 틀'을 지키는지 본다.

    python3 tools/check_frame.py flink/resource.html [다른 문서 …]

장:    [그림] ( 본문 하나 | 안쪽 상자 1~4개 ) [정리] [주의] [다음]
상자:  소제목 [그림] [코드 · 식] 본문 하나
본문:  번호 목록 · 굵은 제목 + 불릿 · 표 중 하나
"""
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VOID = {"br", "img", "hr", "meta", "link", "input", "col"}
MAX_ROWS, MAX_COLS, MAX_CELL_BULLETS, MAX_SUBS, MAX_GROUP_BULLETS = 8, 4, 3, 4, 4


class Node:
    def __init__(self, tag, cls, parent):
        self.tag, self.cls, self.parent, self.kids, self.text = tag, cls, parent, [], ""

    @property
    def kind(self):
        c = self.cls.split()
        for name in ("lead", "fig", "sub", "table-wrap", "formula", "note", "sum", "warn", "next", "figcap", "code"):
            if name in c:
                return {"table-wrap": "표", "fig": "그림", "sub": "상자", "lead": "요약", "formula": "식", "note": "옛 노란 박스",
                        "sum": "정리", "warn": "주의", "next": "다음", "figcap": "작은 글씨 줄", "code": "코드"}[name]
        return {"ol": "번호 목록", "ul": "불릿", "h2": "h2", "h3": "h3", "p": "문단", "pre": "코드"}.get(self.tag, self.tag)

    def find(self, tag):
        out = []
        for k in self.kids:
            if k.tag == tag:
                out.append(k)
            out.extend(k.find(tag))
        return out

    def all_text(self):
        return self.text + "".join(k.all_text() for k in self.kids)


class Tree(HTMLParser):
    def __init__(self):
        super().__init__()
        self.root = Node("root", "", None)
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        if tag in ("svg",):
            self.skip = getattr(self, "skip", 0) + 1
        if getattr(self, "skip", 0):
            return
        n = Node(tag, dict(attrs).get("class") or "", self.cur)
        self.cur.kids.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_endtag(self, tag):
        if getattr(self, "skip", 0):
            if tag == "svg":
                self.skip -= 1
            return
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        if not getattr(self, "skip", 0):
            self.cur.text += data


BODY = ("번호 목록", "불릿", "표")


def check_list(node, where, out):
    """번호 목록: 모든 항목이 굵은 단계 + 하위 불릿. 불릿: 전부 굵은 제목 + 하위 불릿이거나 전부 한 줄. 깊이는 2단까지."""
    items = [k for k in node.kids if k.tag == "li"]
    grouped = [li for li in items if any(k.tag in ("ul", "ol") for k in li.kids)]
    if node.tag == "ul" and not grouped:
        return                                    # 전부 한 줄 불릿
    if len(grouped) != len(items):
        out.append(f"{where}: 한 목록에 굵은 제목 + 하위 불릿과 한 줄 불릿이 섞였다 — 한 가지로")
    singles = 0
    for li in grouped:
        if not any(k.tag == "b" for k in li.kids):
            out.append(f"{where}: 하위 불릿이 있는 항목은 굵은 제목으로 시작한다 ('{li.all_text().strip()[:24]}')")
        leaves = [x for s2 in li.kids if s2.tag in ("ul", "ol") for x in s2.kids if x.tag == "li"]
        singles += len(leaves) == 1
        if len(leaves) > MAX_GROUP_BULLETS:
            out.append(f"{where}: 한 항목의 하위 불릿이 {len(leaves)}개 (최대 {MAX_GROUP_BULLETS}) — 나누거나 줄인다")
        if any(k.tag in ("ul", "ol") for x in leaves for k in x.kids):
            out.append(f"{where}: 불릿이 3단까지 내려감 — 2단까지만")
    if node.tag == "ul" and len(grouped) >= 3 and singles == len(grouped):
        out.append(f"{where}: 굵은 제목마다 불릿이 하나뿐 — 한 줄 불릿이나 '항목 | 내용' 표로")
    if node.tag == "ol" and len(grouped) != len(items):
        out.append(f"{where}: 번호 목록은 모든 항목을 굵은 단계 이름 + 하위 불릿으로")


def check_table(wrap, where, out):
    rows = wrap.find("tr")
    data = [r for r in rows if any(k.tag == "td" for k in r.kids)]
    if len(data) > MAX_ROWS:
        out.append(f"{where}: 표가 {len(data)}행 (최대 {MAX_ROWS}) — 분류별 상자로 나눈다")
    cols = max((len([k for k in r.kids if k.tag in ("td", "th")]) for r in rows), default=0)
    if cols > MAX_COLS:
        out.append(f"{where}: 표가 {cols}열 (최대 {MAX_COLS})")
    if len(data) == 1:
        out.append(f"{where}: 행이 하나뿐인 표 — 불릿으로 쓰거나 다른 표에 합친다")
    if any("figcap" in x.cls for x in wrap.find("span")):
        out.append(f"{where}: 표 칸 안 작은 글씨 — 열을 하나 두거나 불릿으로")
    for td in wrap.find("td"):
        n = len(td.find("li"))
        if n > MAX_CELL_BULLETS:
            out.append(f"{where}: 표 칸 하나에 불릿 {n}개 (최대 {MAX_CELL_BULLETS})")


def check_body(blocks, where, out, in_sub):
    kinds = [b.kind for b in blocks]
    for bad in ("옛 노란 박스", "작은 글씨 줄", "문단"):
        if bad in kinds:
            out.append(f"{where}: '{bad}'은 쓰지 않는다 (정리 · 주의 박스, 표 머리, 상자 이름으로 옮긴다)")
    for b in blocks:
        if b.kind == "식" and in_sub:
            out.append(f"{where}: 안쪽 상자 안의 식 박스 — 본문 불릿이나 표 칸으로")
        elif b.kind == "식" and "=" not in b.all_text():
            out.append(f"{where}: 식 박스에 식이 아닌 메모 ('{b.all_text().strip()[:16]}') — 표 머리나 상자 이름으로")
    bodies = [b for b in blocks if b.kind in BODY]
    if len(bodies) == 0:
        out.append(f"{where}: 본문(목록 · 표)이 없다")
    elif len(bodies) > 1:
        names = " + ".join(b.kind for b in bodies)
        out.append(f"{where}: 본문이 {len(bodies)}개 ({names}) — {'상자를 나눈다' if in_sub else '소제목 상자로 나눈다'}")
    figs = [b for b in blocks if b.kind == "그림"]
    if len(figs) > 1:
        out.append(f"{where}: 그림이 {len(figs)}개 — 하나만")
    if figs and bodies and blocks.index(figs[0]) > blocks.index(bodies[0]):
        out.append(f"{where}: 그림은 본문보다 앞에")
    for b in bodies:
        check_table(b, where, out) if b.kind == "표" else check_list(b, where, out)


def check(page):
    t = Tree()
    t.feed((ROOT / page).read_text(encoding="utf-8"))
    out = []
    sections = [n for n in t.root.find("section") if "chapter" in n.cls]
    for i, sec in enumerate(sections, 1):
        kids = sec.kids
        h2 = next((k for k in kids if k.tag == "h2"), None)
        title = (h2.all_text().strip() if h2 else "?").lstrip("0123456789")
        where = f"{i}장 {title[:16]}"
        blocks = [k for k in kids if k.tag != "h2"]
        tail_kinds = ("정리", "주의", "다음")
        tail = [b for b in blocks if b.kind in tail_kinds]
        main = [b for b in blocks if b.kind not in tail_kinds and b.kind != "요약"]
        leads = [b for b in blocks if b.kind == "요약"]
        if leads:
            out.append(f"{where}: 장 제목 아래 요약 문장은 쓰지 않는다")
        order = [tail_kinds.index(b.kind) for b in tail]
        if order != sorted(order) or len(set(order)) != len(order):
            out.append(f"{where}: 끝 박스는 정리 → 주의 → 다음 순서로 하나씩")
        if tail and blocks[-len(tail):] != tail:
            out.append(f"{where}: 정리 · 주의 박스는 장 맨 끝에")
        subs = [b for b in main if b.kind == "상자"]
        if subs:
            rest = [b for b in main if b.kind not in ("상자", "그림")]
            if rest:
                out.append(f"{where}: 상자를 쓰는 장은 본문을 모두 상자 안에 ({', '.join(b.kind for b in rest)}가 상자 밖에 있다)")
            if len(subs) > MAX_SUBS:
                out.append(f"{where}: 상자가 {len(subs)}개 (최대 {MAX_SUBS}) — 장을 나눈다")
            for s in subs:
                h3 = next((k for k in s.kids if k.tag == "h3"), None)
                name = h3.all_text().strip()[:14] if h3 else "?"
                check_body([k for k in s.kids if k.tag != "h3"], f"{where} > {name}", out, True)
        else:
            check_body(main, where, out, False)
    return out


if __name__ == "__main__":
    total = 0
    for page in sys.argv[1:]:
        hits = check(page)
        total += len(hits)
        print(f"{page}: 틀에서 벗어난 곳 {len(hits)}건")
        for h in hits:
            print("  " + h)
    sys.exit(1 if total else 0)
