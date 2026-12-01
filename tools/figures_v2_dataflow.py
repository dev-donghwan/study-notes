"""v2-dataflow/dataflow 그림. 여백·크기는 svgkit 규칙을 따른다."""
from svgkit import V, Svg, chip, legend


def rec(s, x, y, label, fill="accbg", stroke="acc"):
    """레코드 칩 하나 (폭 34)."""
    s.rect(x, y, 34, 22, fill, stroke, 1.3, 5)
    s.text(x + 17, y + 15, label, 11.5 if len(label) > 2 else 12, "ink", 700, "middle")


def node(s, x, y, w, h, title, sub=None, fill="panel", stroke="acc", sw=1.4, tcolor="ink"):
    s.rect(x, y, w, h, fill, stroke, sw, 8)
    if sub:
        s.text(x + w / 2, y + h / 2 - 3, title, 13, tcolor, 700, "middle")
        s.text(x + w / 2, y + h / 2 + 16, sub, 12, "sub", 600, "middle")
    else:
        s.text(x + w / 2, y + h / 2 + 5, title, 13, tcolor, 700, "middle")


# ------------------------------------------------------------------ 1 데이터가 흐르는 길
def fig_flow():
    s = Svg(0, 0, "데이터가 흐르는 길")
    Y, H = 80, 84
    subs = [(30, "소스 서브태스크", "r7"), (310, "연산자 서브태스크", "r4"), (590, "싱크 서브태스크", "r2")]
    W = 140
    s.zone([(x, Y, W, H) for x, *_ in subs], "TaskManager", "accbg")
    for x, title, r in subs:
        s.rect(x, Y, W, H, "panel", "acc", 1.4, 8)
        s.text(x + W / 2, Y + 26, title, 13, "ink", 700, "middle")
        rec(s, x + W / 2 - 17, Y + 44, r, "warnbg", "warn")
    # 버퍼 두 개: 앞은 모으는 중, 뒤는 내보내는 중
    for bx, bw in ((200, 80), (482, 50)):
        s.rect(bx, Y + 26, bw, 32, "soft", "line", 1.3, 6)
        s.text(bx + bw / 2, Y + 76, "버퍼", 12, "sub", 700, "middle")
    rec(s, 242, Y + 31, "r5")
    rec(s, 204, Y + 31, "r6")
    rec(s, 490, Y + 31, "r3")
    s.arrow([(172, Y + 42), (196, Y + 42)], "acc")
    s.arrow([(282, Y + 42), (306, Y + 42)], "acc")
    s.arrow([(452, Y + 42), (478, Y + 42)], "acc")
    s.arrow([(534, Y + 42), (586, Y + 42)], "acc")
    s.badge(240, Y + 6, "2")
    s.badge(507, Y + 6, "3")
    # 바깥 소스 · 싱크 (아래)
    chip(s, 25, 250, 150, "외부 소스 (예: Kafka)", "soft", "line", h=34)
    chip(s, 580, 250, 160, "외부 싱크 (예: 테이블)", "soft", "line", h=34)
    s.arrow([(100, 248), (100, Y + H + 4)], "acc")
    s.arrow([(660, Y + H + 2), (660, 246)], "acc")
    s.badge(121, 220, "1")
    s.badge(681, 220, "4")
    legend(s, [("서브태스크가 지금 다루는 레코드", "warnbg", "warn"), ("버퍼에서 기다리는 레코드", "accbg", "acc")])
    return s.render()


# ------------------------------------------------------------------ 2 · 3 워터마크 예시
RECS = [(1, 52, 53), (2, 63, 64), (3, 59, 65), (4, 66, 67), (5, 57, 69)]


def _watermark(n, title):
    s = Svg(0, 0, title)
    X = lambda sec: 120 + (sec - 50) * 30          # 10:00:50 ~ 10:01:10
    AY, EY = 70, 290                                 # 도착 축, 발생 축
    lab = lambda sec: f"10:{'00' if sec < 60 else '01'}:{sec % 60:02d}"

    def axis(y, title, below):
        s.add(f'<line x1="{X(50)}" y1="{y}" x2="{X(70)}" y2="{y}" style="stroke:{V["sub"]}" stroke-width="1.6"/>')
        for sec in range(50, 71, 5):
            s.add(f'<line x1="{X(sec)}" y1="{y-4}" x2="{X(sec)}" y2="{y+4}" style="stroke:{V["sub"]}" stroke-width="1.6"/>')
            s.text(X(sec), y + (22 if below else -20), lab(sec), 12, "sub", 600, "middle")
        s.text(20, y + 4, title, 13, "ink", 700)

    # 발생 시각 축 위 윈도우
    s.rect(X(50) - 12, EY - 64, X(60) - X(50) + 10, 56, "accbg", "acc", 1.2, 8)
    s.rect(X(60) + 2, EY - 64, X(70) - X(60) + 10, 56, "okbg", "ok", 1.2, 8)
    s.text(X(50) - 4, EY - 46, "윈도우 10:00 (10:00:50부터 그림)", 12, "acc", 700)
    s.text(X(70) - 4, EY - 46, "윈도우 10:01", 12, "ok", 700, "end")
    axis(AY, "도착 시각", False)
    axis(EY, "발생 시각", True)
    for k, ev, arr in RECS[:n]:
        late = k == 5
        c, f_ = ("bad", "badbg") if late else ("acc", "panel")
        s.add(f'<line x1="{X(arr)}" y1="{AY+12}" x2="{X(ev)}" y2="{EY-23}" style="stroke:{V[c]}" '
              f'stroke-width="1.8" opacity="0.8"/>')
        for cx, cy in ((X(arr), AY), (X(ev), EY - 22)):
            s.add(f'<circle cx="{cx}" cy="{cy}" r="11" style="fill:{V[f_]};stroke:{V[c]}" stroke-width="2"/>')
            s.text(cx, cy + 4.5, str(k), 12, "bad" if late else "ink", 700, "middle")
    # 워터마크 (4번 도착 뒤)
    wx = X(61)
    s.add(f'<line x1="{wx}" y1="{EY-84}" x2="{wx}" y2="{EY+34}" style="stroke:{V["warn"]}" stroke-width="2.4" stroke-dasharray="6 4"/>')
    s.text(wx + 8, EY + 48, "워터마크 10:01:00.999 (4번 도착 뒤)", 12, "warn", 700)
    items = [("윈도우에 들어간 레코드", "panel", "acc")]
    if n >= 5:
        items.append(("마감 뒤 도착한 레코드", "badbg", "bad"))
    legend(s, items)
    y = s.next_y(-8)
    s.text(s.bb[0], y + 4, "숫자 = 도착 순서 · 선 = 같은 레코드의 발생 시각과 도착 시각", 12, "sub", 600)
    return s.render()


def fig_watermark():
    return _watermark(4, "발생 시각과 도착 시각, 워터마크")


def fig_late():
    return _watermark(5, "마감 뒤에 온 5번 레코드")


# ------------------------------------------------------------------ 3 쉬는 파티션
def fig_idle():
    s = Svg(0, 0, "쉬는 파티션과 워터마크")
    rows = [
        (0, "기본", "10:00:39.999", "윈도우 10:00 마감 못 함", "bad", "badbg", False),
        (190, "withIdleness", "10:01:00.999", "윈도우 10:00 마감", "ok", "okbg", True),
    ]
    for y0, tag, out, res, c, fbg, idle in rows:
        s.text(20, y0 + 20, tag, 13, "ink", 700)
        p0 = (40, y0 + 74, 210, 32)
        p1 = (40, y0 + 118, 210, 32)
        mn = (300, y0 + 74, 120, 76)
        s.zone([p0, p1, mn], "소스 서브태스크 (Kafka 파티션별 워터마크)", "accbg")
        chip(s, *p0[:3], "파티션 0: 10:01:00.999", "panel", "acc", h=32)
        chip(s, *p1[:3], "파티션 1 (쉼)" + (": idle 표시" if idle else ": 10:00:39.999"),
             "soft", "line", tcolor="sub", h=32, dash="4 3" if idle else None)
        node(s, *mn, "가장 작은 값")
        s.arrow([(252, y0 + 90), (296, y0 + 104)], "acc")
        if not idle:
            s.arrow([(252, y0 + 134), (296, y0 + 120)], "sub")
        chip(s, 500, y0 + 80, 220, "워터마크 " + out, fbg, c, tcolor=c, h=32)
        s.text(610, y0 + 138, res, 12, c, 700, "middle")
        s.arrow([(436, y0 + 112), (496, y0 + 98)], c)
    return s.render()


# ------------------------------------------------------------------ 4 백프레셔
def fig_backpressure():
    s = Svg(0, 0, "백프레셔")
    Y = 90
    node(s, 20, Y, 80, 60, "Kafka", None, "soft", "line")
    node(s, 130, Y, 110, 60, "소스", "서브태스크")
    node(s, 320, Y, 90, 60, "연산자 A")
    node(s, 490, Y, 90, 60, "연산자 B", "느림", "badbg", "bad", 2.4, "bad")
    node(s, 660, Y, 90, 60, "싱크")
    s.arrow([(102, Y + 30), (126, Y + 30)], "acc")
    s.text(114, Y - 8, "읽기", 12, "acc", 700, "middle")
    for x, full in ((250, True), (420, True), (590, False)):
        s.rect(x, Y + 18, 60, 24, "panel", "bad" if full else "line", 1.4, 5)
        if full:
            s.rect(x + 2, Y + 20, 56, 20, "badbg", "bad", 0, 4)
        s.text(x + 30, Y + 62, "가득 참" if full else "여유", 12, "bad" if full else "sub", 700, "middle")
    s.arrow([(535, Y - 4), (535, 40), (185, 40), (185, Y - 6)], "bad", dash=True)
    s.text(360, 30, "막힘이 앞쪽으로 번짐", 12, "bad", 700, "middle")
    s.arrow([(600, Y - 16), (750, Y - 16)], "acc")
    s.text(675, Y - 24, "데이터 방향", 12, "acc", 700, "middle")
    s.text(60, Y + 80, "lag 쌓임", 12, "bad", 700, "middle")
    s.badge(535, Y + 86, "1", "bad")
    s.badge(450, Y + 86, "2", "bad")
    s.badge(280, Y + 86, "3", "bad")
    s.badge(60, Y + 104, "4", "bad")
    return s.render()


FIGS = {
    "v2-dataflow-flow": fig_flow,
    "v2-dataflow-watermark": fig_watermark,
    "v2-dataflow-late": fig_late,
    "v2-dataflow-idle": fig_idle,
    "v2-dataflow-backpressure": fig_backpressure,
}
