"""v2-replication/replication 그림. 오프셋은 0부터. 예시: 파티션 하나, 복제본 A(리더) · B · C. 여백은 svgkit 규칙."""
from svgkit import V, Svg, chip, legend  # noqa: F401

CW, CG = 30, 8          # 로그 칸 폭 · 간격
KIND = {                # 칸 모양: (채움, 테두리, 글자색, 점선)
    "old": ("panel", "line", "ink", None),
    "acc": ("accbg", "acc", "ink", None),
    "ok": ("okbg", "ok", "ink", None),
    "out": ("panel", "line", "sub", "4 3"),
    "cut": ("panel", "bad", "bad", "4 3"),
}


def log(s, x, y, name, cells, note=None, note_color="sub"):
    """cells = [(라벨, 모양)]. 칸은 x 에서 시작, 이름은 왼쪽 76px 자리."""
    s.text(x - 76, y + 17, name, 12, "sub", 700)
    for i, (t, k) in enumerate(cells):
        f, st, tc, d = KIND[k]
        s.rect(x + i * (CW + CG), y, CW, 24, f, st, 1.3, 4, d)
        s.text(x + i * (CW + CG) + CW / 2, y + 16.5, t, 12, tc, 700, "middle")
    if note:
        s.text(x + len(cells) * (CW + CG) + 6, y + 17, note, 12, note_color, 700)


def hw_mark(s, x, idx, y0, y1):
    """idx 번째 칸 앞에 HW 선."""
    hx = x + idx * (CW + CG) - CG / 2
    s.add(f'<line x1="{hx}" y1="{y0}" x2="{hx}" y2="{y1}" style="stroke:{V["warn"]}" stroke-width="2" stroke-dasharray="5 4"/>')
    return hx


def cells(n, new=None, kind="acc", base="old"):
    return [(str(i), kind if new is not None and i >= new else base) for i in range(n)]


# ------------------------------------------------------------- (0) 전체 구성
def fig_overview():
    s = Svg(0, 0, "한 파티션의 복제 구성")
    ctl = chip(s, 250, 20, 170, "컨트롤러 (KRaft)", "panel", "line")
    pro = chip(s, 20, 120, 110, "프로듀서", "panel", "line")
    con = chip(s, 20, 200, 110, "컨슈머", "panel", "line")
    lead = chip(s, 250, 160, 170, "A (리더)", "accbg", "acc", h=34)
    fb = chip(s, 560, 120, 150, "B (팔로워)", "okbg", "ok")
    fc = chip(s, 560, 200, 150, "C (팔로워)", "okbg", "ok")
    # ① 쓰기
    s.arrow([(132, 135), (246, 170)], "acc")
    s.text(160, 140, "쓰기", 12, "sub", 700)
    s.badge(190, 116, "1", "acc")
    # ② fetch 요청: 팔로워 → 리더
    s.arrow([(556, 135), (424, 170)], "ok")
    s.arrow([(556, 215), (424, 184)], "ok")
    s.text(456, 140, "fetch 요청", 12, "sub", 700)
    s.badge(530, 116, "2", "ok")
    # ③ 읽기: 컨슈머 → 리더
    s.arrow([(132, 215), (246, 186)], "sub")
    s.text(160, 228, "읽기", 12, "sub", 700)
    s.badge(190, 238, "3", "acc")
    return s.render()


# ------------------------------------------------------------- (1) fetch 와 HW 가 퍼지는 순서
ROW_H, ROW_GAP = 92, 10
LX = 300


def fig_fetch():
    s = Svg(0, 0, "팔로워 fetch와 HW 갱신 순서")
    rows = [
        ("리더에 4 씀", cells(5, 4), "LEO 5 · HW 4", cells(4), "LEO 4 · HW 4", 4, 4, None),
        ("B fetch (4부터)", cells(5), "LEO 5 · HW 4", cells(5, 4), "LEO 5 · HW 4", 4, 4, "응답: HW 4"),
        ("B fetch (5부터)", cells(5), "LEO 5 · HW 5", cells(5), "LEO 5 · HW 4", 5, 4, "acks=all 응답"),
        ("B HW 갱신", cells(5), "LEO 5 · HW 5", cells(5), "LEO 5 · HW 5", 5, 5, "응답: HW 5"),
    ]
    for i, (title, lc, ln, fc, fn, lhw, fhw, note) in enumerate(rows):
        y = 20 + i * (ROW_H + ROW_GAP)
        s.rect(20, y, 720, ROW_H, "soft", "line", 1.1, 10)
        s.badge(42, y + ROW_H / 2, str(i + 1), "ok" if i == 2 else "acc")
        s.text(62, y + ROW_H / 2 + 4.5, title, 13, "ink", 700)
        log(s, LX, y + 14, "A (리더)", lc, ln, "warn" if i == 2 else "sub")
        log(s, LX, y + 54, "B", fc, fn, "warn" if i == 3 else "sub")
        hw_mark(s, LX, lhw, y + 8, y + 42)
        hw_mark(s, LX, fhw, y + 48, y + 84)
        if note:
            chip(s, 590, y + 31, 136, note, "okbg" if i == 2 else "panel", "ok" if i == 2 else "line", size=12)
    y = 20 + len(rows) * (ROW_H + ROW_GAP) + 4
    s.add(f'<line x1="{LX}" y1="{y + 7}" x2="{LX + 22}" y2="{y + 7}" style="stroke:{V["warn"]}" stroke-width="2" stroke-dasharray="5 4"/>')
    s.text(LX + 30, y + 12, "HW (이 선 앞까지 컨슈머가 읽음)", 12, "sub", 600)
    return s.render()


# ------------------------------------------------------------- (2) ISR
def fig_isr():
    s = Svg(0, 0, "ISR과 HW")
    X = 170
    s.zone([(40, 60, 420, 24), (40, 94, 420, 24)], "ISR", "tm")
    log(s, X, 60, "A (리더)", cells(6, 5), "LEO 6")
    log(s, X, 94, "B", cells(5), "LEO 5")
    log(s, X, 160, "C", [(str(i), "out") for i in range(2)], "LEO 2")
    hx = hw_mark(s, X, 5, 52, 196)
    s.text(hx + 20, 214, "HW 5", 12, "warn", 700)
    s.badge(80, 40, "1", "acc")
    s.badge(hx, 210, "2", "warn")
    s.badge(40, 172, "3", "bad")
    return s.render()


# ------------------------------------------------------------- (3) leader epoch 로 맞추기
def fig_epoch():
    s = Svg(0, 0, "leader epoch로 로그를 맞추는 과정")
    E1 = [(str(i), "acc") for i in range(5)]
    rows = [
        ("A가 리더 (epoch 1)", [("A (리더)", E1 + [("5", "acc")]), ("B", list(E1))], None),
        ("B가 리더 (epoch 2)", [("A (죽음)", [(str(i), "out") for i in range(6)]),
                                    ("B (리더)", E1 + [("5", "ok")])], None),
        ("A 복귀 → 5 잘라냄", [("A", E1 + [("5", "cut")]), ("B (리더)", E1 + [("5", "ok")])],
         "epoch 1 끝 = 5"),
        ("B에서 5를 받아 옴", [("A", E1 + [("5", "ok")]), ("B (리더)", E1 + [("5", "ok")])], None),
    ]
    for i, (title, logs, note) in enumerate(rows):
        y = 20 + i * (ROW_H + ROW_GAP)
        s.rect(20, y, 720, ROW_H, "soft", "line", 1.1, 10)
        s.badge(42, y + ROW_H / 2, str(i + 1), "bad" if i == 1 else "acc")
        s.text(62, y + ROW_H / 2 + 4.5, title, 13, "ink", 700)
        for k, (name, cs) in enumerate(logs):
            log(s, LX, y + 14 + k * 40, name, cs)
        if note:
            chip(s, 590, y + 31, 136, note, "panel", "line", size=12)
    y = 20 + len(rows) * (ROW_H + ROW_GAP) + 4
    legend(s, [("epoch 1에 쓴 레코드", "accbg", "acc"), ("epoch 2에 쓴 레코드", "okbg", "ok")], x=LX - 76, y=y)
    s.rect(LX + 300, y, 18, 14, "panel", "bad", 1.4, 4, "4 3")
    s.text(LX + 326, y + 11.5, "잘라냄", 12, "sub", 600)
    return s.render()


FIGS = {
    "v2-replication-overview": fig_overview,
    "v2-replication-fetch": fig_fetch,
    "v2-replication-isr": fig_isr,
    "v2-replication-epoch": fig_epoch,
}
