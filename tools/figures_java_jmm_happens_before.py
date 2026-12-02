"""java/happens-before 그림. 예시는 data · ready (처음엔 0 · false), i · j. 여백은 svgkit 규칙."""
from svgkit import V, Svg, chip, legend  # noqa: F401

T1 = ("accbg", "acc")
T2 = ("okbg", "ok")


def node(s, x, y, w, label, who, badge=None, h=30, dash=None):
    """스레드 동작 상자. badge 가 있으면 상자 왼쪽 안에 번호를 둔다."""
    fill, stroke = who
    if badge:
        s.rect(x, y, w, h, fill, stroke, 1.4, 7, dash)
        s.text(x + 30 + (w - 30) / 2, y + h / 2 + 12.5 * 0.38, label, 12.5, "ink", 700, "middle")
        s.badge(x + 16, y + h / 2, badge, stroke)
    else:
        chip(s, x, y, w, label, fill, stroke, dash=dash)


# ------------------------------------------------------------- (1) 순차 일관성: 실행 순서 하나
def fig_sc():
    s = Svg(0, 0, "순차 일관성의 실행 순서 세 가지")
    names = {"d": ("data = 42", T1), "r": ("ready = true", T1),
             "a": ("r1 = ready", T2), "b": ("r2 = data", T2)}
    rows = [("drab", "r1 true · r2 42"),
            ("adrb", "r1 false · r2 42"),
            ("abdr", "r1 false · r2 0")]
    W, G = 104, 22
    s.text(20, 14, "실행 순서 (왼쪽 → 오른쪽)", 12, "sub", 700)
    for i, (order, res) in enumerate(rows):
        y = 30 + i * 52
        for k, c in enumerate(order):
            label, who = names[c]
            x = 20 + k * (W + G)
            chip(s, x, y, W, label, who[0], who[1])
            if k < 3:
                s.arrow([(x + W + 2, y + 15), (x + W + G - 3, y + 15)], "sub")
        chip(s, 20 + 4 * (W + G) + 6, y, 150, res, "panel", "line", size=12)
    legend(s, [("T1", *T1), ("T2", *T2)])
    return s.render()


# ------------------------------------------------------------- (2) 재정렬: ready 가 먼저 보임
def fig_reorder():
    s = Svg(0, 0, "재정렬로 ready는 true인데 data는 0")
    # 왼쪽: T1 코드 순서
    s.zone([(30, 70, 150, 30), (30, 130, 150, 30)], "T1 코드 순서", "panel", top=70)
    chip(s, 30, 70, 150, "data = 42", *T1)
    chip(s, 30, 130, 150, "ready = true", *T1)
    s.arrow([(105, 102), (105, 126)], "sub")
    # 오른쪽: 실제 실행 (시간은 아래로)
    X1, X2, W = 290, 520, 200
    s.text(X1 + W / 2, 36, "T1", 13, "acc", 700, "middle")
    s.text(X2 + W / 2, 36, "T2", 13, "ok", 700, "middle")
    rows = [(X1, "ready = true", T1, "1"), (X2, "r1 = ready → true", T2, "2"),
            (X2, "r2 = data → 0", T2, "3"), (X1, "data = 42", T1, "4")]
    for i, (x, label, who, b) in enumerate(rows):
        node(s, x, 50 + i * 44, W, label, who, b)
    s.arrow([(196, 115), (282, 115)], "warn")
    s.text(239, 106, "재정렬", 12, "warn", 700, "middle")
    s.arrow([(740, 50), (740, 220)], "sub")
    s.text(748, 140, "시간", 12, "sub", 700)
    return s.render()


# ------------------------------------------------------------- (3) 동기화 없는 data · ready: 읽기가 볼 수 있는 쓰기
def fig_race():
    s = Svg(0, 0, "동기화 없는 data 읽기가 볼 수 있는 쓰기")
    X1, X2, W = 40, 360, 160
    chip(s, 120, 20, 320, "기본값 쓰기 (data = 0, ready = false)", "panel", "line")
    s.text(X1 - 8, 130, "T1", 13, "acc", 700, "end")
    s.text(X2 - 8, 130, "T2", 13, "ok", 700, "end")
    chip(s, X1, 110, W, "data = 42", *T1)
    chip(s, X1, 190, W, "ready = true", *T1)
    chip(s, X2, 110, W, "r1 = ready", *T2)
    chip(s, X2, 190, W, "r2 = data", *T2)
    s.arrow([(200, 52), (X1 + W / 2, 106)], "sub")
    s.arrow([(360, 52), (X2 + W / 2, 106)], "sub")
    s.arrow([(X1 + W / 2, 142), (X1 + W / 2, 186)], "sub")
    s.arrow([(X2 + W / 2, 142), (X2 + W / 2, 186)], "sub")
    s.arrow([(X1 + W + 4, 128), (X2 - 6, 202)], "bad", dash=True)
    s.text(282, 150, "hb 없음", 12, "bad", 700, "middle")
    chip(s, 560, 190, 170, "볼 수 있는 값: 0 · 42", "warnbg", "warn", size=12)
    s.arrow([(X2 + W + 2, 205), (556, 205)], "sub")
    y = s.next_y()
    s.add(f'<line x1="40" y1="{y + 7}" x2="64" y2="{y + 7}" style="stroke:{V["sub"]}" stroke-width="2"/>')
    s.text(72, y + 12, "hb", 12, "sub", 600)
    s.add(f'<line x1="120" y1="{y + 7}" x2="144" y2="{y + 7}" style="stroke:{V["bad"]}" stroke-width="2" stroke-dasharray="6 4"/>')
    s.text(152, y + 12, "충돌하는 접근 (hb 없음 = data race)", 12, "sub", 600)
    return s.render()


# ------------------------------------------------------------- (4) volatile ready: release → acquire
def fig_volatile():
    s = Svg(0, 0, "volatile ready로 생기는 hb")
    X1, X2, W = 40, 400, 200
    s.text(X1 + W / 2, 40, "T1", 13, "acc", 700, "middle")
    s.text(X2 + W / 2, 40, "T2", 13, "ok", 700, "middle")
    node(s, X1, 60, W, "data = 42", T1, "1")
    node(s, X1, 140, W, "ready = true", T1, "2")
    node(s, X2, 140, W, "r1 = ready → true", T2, "3")
    node(s, X2, 220, W, "r2 = data → 42", T2, "4")
    s.arrow([(X1 + W / 2, 92), (X1 + W / 2, 136)], "sub")
    s.text(X1 + W / 2 + 10, 119, "프로그램 순서", 12, "sub", 600)
    s.arrow([(X1 + W + 2, 155), (X2 - 4, 155)], "acc")
    s.text((X1 + W + X2) / 2, 146, "synchronizes-with", 12, "acc", 700, "middle")
    s.text(X1 + W + 8, 172, "release", 12, "sub", 600)
    s.text(X2 - 8, 172, "acquire", 12, "sub", 600, "end")
    s.arrow([(X2 + W / 2, 172), (X2 + W / 2, 216)], "sub")
    s.text(X2 + W / 2 + 10, 199, "프로그램 순서", 12, "sub", 600)
    s.arrow([(X1 - 2, 75), (20, 75), (20, 272), (X2 + W / 2, 272), (X2 + W / 2, 254)], "ok", dash=True)
    s.text(260, 266, "hb(①, ④): 전이", 12, "ok", 700, "middle")
    return s.render()


# ------------------------------------------------------------- (5) 모니터 m: unlock → lock
def fig_monitor():
    s = Svg(0, 0, "모니터 unlock에서 lock으로 생기는 hb")
    X1, X2, W = 40, 400, 200
    s.zone([(X1, 70, W, 30), (X1, 190, W, 30)], "T1이 m을 쥔 구간", "accbg", top=70)
    s.zone([(X2, 250, W, 30), (X2, 330, W, 30)], "T2가 m을 쥔 구간", "okbg", top=250)
    node(s, X1, 70, W, "lock m", T1, "1")
    node(s, X1, 130, W, "i++ · j++", T1, "2")
    node(s, X1, 190, W, "unlock m", T1, "3")
    node(s, X2, 250, W, "lock m", T2, "4")
    node(s, X2, 330, W, "i · j 읽기 → unlock m", T2, "5")
    s.arrow([(X1 + W / 2, 102), (X1 + W / 2, 126)], "sub")
    s.arrow([(X1 + W / 2, 162), (X1 + W / 2, 186)], "sub")
    s.arrow([(X2 + W / 2, 282), (X2 + W / 2, 326)], "sub")
    s.arrow([(X1 + W + 4, 205), (X2 - 6, 262)], "acc")
    s.text(330, 200, "synchronizes-with", 12, "acc", 700, "middle")
    return s.render()


FIGS = {
    "java-jmm-sc": fig_sc,
    "java-jmm-reorder": fig_reorder,
    "java-jmm-race": fig_race,
    "java-jmm-volatile": fig_volatile,
    "java-jmm-monitor": fig_monitor,
}
