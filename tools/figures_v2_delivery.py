"""v2-delivery/delivery-guarantee 그림. 여백은 svgkit 규칙. 그림 폭은 760 이하."""
from svgkit import V, Svg, chip, text_width


def cross(s, x, cy):
    s.add(f'<circle cx="{x}" cy="{cy}" r="11" style="fill:{V["bad"]}"/>')
    s.o.append(f'<text x="{x}" y="{cy + 4.5}" font-size="12" fill="#fff" font-weight="700" '
               f'text-anchor="middle">✕</text>')


def cw(label):
    return round(text_width(label, 12, 700) + 20)


def flow_row(s, y, title, steps, result, x0=20, w=700):
    """한 줄 장면: 제목 + 왼쪽 → 오른쪽 단계 + 결과 칩."""
    s.rect(x0, y, w, 86, "soft", "line", 1.2, 10)
    s.text(x0 + 16, y + 26, title, 13, "ink", 700)
    x, cy = x0 + 16, y + 58
    for t, kind in steps:
        if kind == "crash":
            cross(s, x + 11, cy)
            s.text(x + 27, cy + 4.5, t, 12, "bad", 700)
            wd = 27 + text_width(t, 12, 700)
        else:
            f, st = {"step": ("panel", "line"), "commit": ("accbg", "acc")}[kind]
            wd = cw(t)
            chip(s, x, cy - 15, wd, t, f, st, size=12)
        s.arrow([(x + wd + 5, cy), (x + wd + 18, cy)], "sub", sw=1.4)
        x += wd + 24
    t, c = result
    chip(s, x, cy - 15, cw(t), t, c + "bg", c, c, size=12)
    assert x + cw(t) <= x0 + w - 8, (title, x + cw(t))


# ------------------------------------------------------------- (1) 유실 · 중복이 생기는 자리
def fig_map():
    s = Svg(0, 0, "프로듀서에서 외부 저장까지의 경로와 세 구역")
    prod = (34, 60, 110, 34)
    leader = (230, 60, 80, 34)
    f1, f2 = (196, 140, 70, 30), (284, 140, 70, 30)
    cons = (440, 60, 110, 34)
    s.zone([prod], "프로듀서", "soft")
    s.zone([leader, f1, f2], "브로커", "tm")
    s.zone([cons], "컨슈머", "soft")
    chip(s, *prod[:3], "앱 · send()", h=34)
    chip(s, *leader[:3], "리더", "accbg", "acc", h=34)
    chip(s, *f1[:3], "팔로워", h=30)
    chip(s, *f2[:3], "팔로워", h=30)
    chip(s, *cons[:3], "poll · 처리", h=34)
    chip(s, 620, 60, 100, "외부 저장", "okbg", "ok", h=34)
    # 프로듀서 → 리더 (보냄)
    s.arrow([(146, 77), (226, 77)], "acc")
    # 팔로워 → 리더 (fetch 요청)
    s.arrow([(231, 138), (256, 98)], "sub", sw=1.6)
    s.arrow([(319, 138), (290, 98)], "sub", sw=1.6)
    s.text(273, 126, "fetch", 12, "sub", 700, "middle")
    # 컨슈머 → 리더 (poll 요청)
    s.arrow([(438, 77), (314, 77)], "sub", sw=1.6)
    s.text(397, 96, "poll", 12, "sub", 700, "middle")
    # 컨슈머 → 외부 저장 (쓰기)
    s.arrow([(552, 77), (616, 77)], "acc")
    # 오프셋 커밋 (컨슈머 → 브로커)
    s.arrow([(495, 96), (495, 214), (330, 214), (330, 190)], "sub", dash=True, sw=1.6)
    s.text(412, 234, "오프셋 커밋", 12, "sub", 700, "middle")
    # 번호 = 구역
    s.badge(104, 44, "1", "acc")
    s.badge(252, 44, "2", "acc")
    s.badge(510, 44, "3", "acc")
    return s.render()


# ------------------------------------------------------------- (2) 콜백 에러 처리
def fig_send_callback():
    s = Svg(0, 0, "콜백에서 전송 실패를 버릴 때와 처리할 때")
    flow_row(s, 20, "콜백 에러를 버림",
             [("send()", "step"), ("재시도 반복", "step"), ("120초 초과", "crash"), ("에러 로그만", "step")],
             ("레코드 유실", "bad"))
    flow_row(s, 120, "콜백에서 처리",
             [("send()", "step"), ("재시도 반복", "step"), ("120초 초과", "crash"), ("재처리 큐 · 앱 중단", "commit")],
             ("다시 보낼 수 있음", "ok"))
    return s.render()


# ------------------------------------------------------------- (3) outbox 흐름 (시간 레인)
LANE_H, LANE_GAP, TOP = 50, 8, 44


def lanes(s, names, x1, size=12):
    ys = {}
    for i, n in enumerate(names):
        y = TOP + i * (LANE_H + LANE_GAP)
        s.rect(20, y, x1 - 20, LANE_H, "soft", "line", 1.1, 10)
        s.text(34, y + LANE_H / 2 + 4.5, n, size, "sub", 700)
        ys[n] = y + (LANE_H - 30) / 2
    return ys, TOP + len(names) * (LANE_H + LANE_GAP) - LANE_GAP


def time_axis(s, x0, x1, y):
    s.arrow([(x0, y), (x1, y)], "sub", sw=1.4)
    s.text(x1, y + 20, "시간", 12, "sub", 600, "end")


def fig_outbox():
    s = Svg(0, 0, "outbox 패턴의 흐름")
    names = ("앱", "DB: orders", "DB: outbox", "릴레이 (폴러 / CDC)", "Kafka 토픽")
    COLS, W, X1 = (246, 378, 510, 642), 124, 720
    ys, bottom = lanes(s, names, X1)
    app, orders, outbox, relay, topic = names

    def at(col, lane, label, fill="panel", stroke="line", tcolor="ink", dash=None, w=W, dx=0):
        chip(s, COLS[col] - w / 2 + dx, ys[lane], w, label, fill, stroke, tcolor, size=12, dash=dash)

    # 1 한 DB 트랜잭션
    at(0, app, "BEGIN … COMMIT", "accbg", "acc")
    at(0, orders, "주문 INSERT", w=96, dx=-14)
    at(0, outbox, "outbox INSERT", "panel", "acc")
    s.arrow([(COLS[0] - 20, ys[app] + 32), (COLS[0] - 20, ys[orders] - 2)], "acc", sw=1.4)
    s.arrow([(COLS[0] + 48, ys[app] + 32), (COLS[0] + 48, ys[outbox] - 2)], "acc", sw=1.4)
    # 2 미발행 행 읽기
    at(1, relay, "미발행 행 읽기")
    s.arrow([(COLS[0] + W / 2 + 2, ys[outbox] + 15), (COLS[1] - 20, ys[outbox] + 15),
             (COLS[1] - 20, ys[relay] - 2)], "sub", sw=1.4)
    # 3 send
    at(2, relay, "send() 키=주문 id", "accbg", "acc")
    at(2, topic, "OrderCreated", "okbg", "ok")
    s.arrow([(COLS[1] + W / 2 + 2, ys[relay] + 15), (COLS[2] - W / 2 - 4, ys[relay] + 15)], "sub", sw=1.4)
    s.arrow([(COLS[2], ys[relay] + 32), (COLS[2], ys[topic] - 2)], "acc", sw=1.4)
    # 4 성공 응답 → published_at 기록
    at(3, outbox, "published_at 기록", "okbg", "ok")
    at(3, relay, "성공 응답 받음", "okbg", "ok")
    s.arrow([(COLS[2] + W / 2 + 2, ys[topic] + 15), (COLS[3], ys[topic] + 15), (COLS[3], ys[relay] + 34)],
            "ok", dash=True, sw=1.4)
    s.arrow([(COLS[3], ys[relay] - 2), (COLS[3], ys[outbox] + 34)], "ok", sw=1.4)
    for i, c in enumerate(COLS):
        s.badge(c, TOP - 18, str(i + 1), "ok" if i == 3 else "acc")
    time_axis(s, 190, X1 - 10, bottom + 16)
    return s.render()


# ------------------------------------------------------------- (4) acks 와 리더 장애
CELL_W, CELL_G = 30, 4


def log_row(s, x, y, name, n, new_from=None, color="ok", lost=False, note=None):
    s.text(x, y + 17, name, 12, "sub", 700)
    cx0 = x + 70
    for i in range(n):
        cx = cx0 + i * (CELL_W + CELL_G)
        hot = new_from is not None and i + 1 >= new_from
        if lost and hot:
            s.rect(cx, y, CELL_W, 24, "panel", "bad", 1.3, 4, "4 3")
            s.text(cx + CELL_W / 2, y + 16.5, str(i + 1), 12, "bad", 700, "middle")
        else:
            s.rect(cx, y, CELL_W, 24, color + "bg" if hot else "panel", color if hot else "line", 1.3, 4)
            s.text(cx + CELL_W / 2, y + 16.5, str(i + 1), 12, "ink", 700, "middle")
    if note:
        s.text(cx0 + n * (CELL_W + CELL_G) + 6, y + 17, note, 12, "sub", 700)


def acks_panel(s, x, title, follower_a, b_note, ok):
    y, PW = 20, 340
    s.rect(x, y, PW, 262, "soft", "line", 1.2, 12)
    s.text(x + 16, y + 26, title, 13, "ink", 700)
    log_row(s, x + 16, y + 42, "리더", 5, 4, "acc")
    log_row(s, x + 16, y + 72, "팔로워 A", follower_a, 4, "acc")
    log_row(s, x + 16, y + 102, "팔로워 B", 3, note=b_note)
    chip(s, x + 16, y + 136, 96, "성공 응답", "okbg", "ok", size=12, h=28)
    s.text(x + 122, y + 155, "4, 5에 대해", 12, "sub", 700)
    s.badge(x + PW - 26, y + 150, "1", "acc")
    s.add(f'<line x1="{x + 16}" y1="{y + 178}" x2="{x + PW - 16}" y2="{y + 178}" '
          f'style="stroke:{V["line"]}" stroke-width="1.2"/>')
    cross(s, x + 27, y + 198)
    s.text(x + 46, y + 203, "리더 장애 → A가 새 리더", 12, "ink", 700)
    s.badge(x + PW - 26, y + 198, "2", "acc")
    log_row(s, x + 16, y + 222, "새 리더", 5, 4, "ok" if ok else "bad", lost=not ok,
            note="남음" if ok else "유실")
    s.badge(x + PW - 26, y + 234, "3", "ok" if ok else "bad")


def fig_acks():
    s = Svg(0, 0, "acks 설정에 따른 리더 장애 결과")
    acks_panel(s, 20, "acks=1", 3, None, False)
    acks_panel(s, 376, "acks=all · min.insync.replicas=2", 5, "ISR 밖", True)
    return s.render()


# ------------------------------------------------------------- (5) unclean 리더 선출
CELL = {"old": ("panel", "line", "ink", None), "acc": ("accbg", "acc", "ink", None),
        "out": ("panel", "line", "sub", "4 3"), "cut": ("panel", "bad", "bad", "4 3")}


def cellrow(s, x, y, name, cells, note=None, note_color="bad"):
    s.text(x - 96, y + 17, name, 12, "sub", 700)
    for i, (t, k) in enumerate(cells):
        f, st, tc, d = CELL[k]
        s.rect(x + i * 34, y, 30, 24, f, st, 1.3, 4, d)
        s.text(x + i * 34 + 15, y + 16.5, t, 12, tc, 700, "middle")
    if note:
        s.text(x + len(cells) * 34 + 6, y + 17, note, 12, note_color, 700)


def fig_unclean():
    s = Svg(0, 0, "ISR이 모두 죽었을 때 unclean 리더 선출")
    UR_H, UR_GAP, LX = 84, 8, 332
    a_all = [(str(i), "old") for i in range(1, 4)] + [(str(i), "acc") for i in range(4, 6)]
    a_dead = [(str(i), "out") for i in range(1, 6)]
    b3 = [(str(i), "old") for i in range(1, 4)]
    rows = [
        ("리더 장애 → A가 리더", "bad", [("A (리더 · ISR)", a_all, None), ("B (ISR 밖)", b3, None)],
         ("새 쓰기 거절 (ISR 1 < 2)", "warnbg", "warn")),
        ("A 장애", "bad", [("A (죽음)", a_dead, None), ("B (ISR 밖)", b3, None)], None),
        ("unclean 끔", "warn", [("A (죽음)", a_dead, None), ("B (ISR 밖)", b3, None)],
         ("A 복귀까지 파티션 멈춤", "warnbg", "warn")),
        ("unclean 켬", "bad", [("A (죽음)", a_dead, None),
                              ("B (리더)", b3 + [(str(i), "cut") for i in range(4, 6)], "4, 5 유실")], None),
    ]
    for i, (title, color, logs, chipd) in enumerate(rows):
        y = 20 + i * (UR_H + UR_GAP)
        s.rect(20, y, 700, UR_H, "soft", "line", 1.1, 10)
        s.badge(42, y + UR_H / 2, str(i + 1), color)
        s.text(62, y + UR_H / 2 + 4.5, title, 13, "ink", 700)
        for k, (name, cs, note) in enumerate(logs):
            cellrow(s, LX, y + 14 + k * 32, name, cs, note)
        if chipd:
            t, f, st = chipd
            chip(s, 524, y + 27, 180, t, f, st, st, size=12)
    return s.render()


# ------------------------------------------------------------- (6) 오프셋 커밋 시점
def fig_commit():
    s = Svg(0, 0, "처리 전 커밋과 처리 후 커밋에서의 장애")
    flow_row(s, 20, "처리 전에 커밋",
             [("poll 101 ~ 150", "step"), ("커밋 151", "commit"), ("처리 중", "step"), ("장애", "crash"),
              ("151부터 읽음", "step")], ("101 ~ 150 유실", "bad"))
    flow_row(s, 120, "처리 후에 커밋",
             [("poll 101 ~ 150", "step"), ("처리 완료", "step"), ("장애", "crash"), ("커밋 못 함", "step"),
              ("101부터 읽음", "step")], ("101 ~ 150 두 번", "warn"))
    return s.render()


# ------------------------------------------------------------- (7) 보존 기간을 넘긴 lag
def fig_retention():
    s = Svg(0, 0, "보존 기간이 지나 커밋한 오프셋이 지워졌을 때")
    s.rect(20, 20, 700, 168, "soft", "line", 1.2, 12)
    s.text(36, 104, "파티션 로그", 13, "ink", 700)
    X0, SW, SG = 150, 122, 8
    segs = (("0 ~ 99", True), ("100 ~ 199", True), ("200 ~ 299", False), ("300 ~ 399", False))
    for i, (t, gone) in enumerate(segs):
        x = X0 + i * (SW + SG)
        if gone:
            chip(s, x, 82, SW, t + " (삭제)", "panel", "bad", "bad", h=34, size=12, dash="5 4")
        else:
            chip(s, x, 82, SW, t, "panel", "line", h=34, size=12)
    # 커밋 101 (위)
    cx = X0 + SW + SG + 8
    s.add(f'<path d="M{cx - 7},62 L{cx + 7},62 L{cx},74 z" style="fill:{V["warn"]}"/>')
    s.text(cx - 12, 72, "커밋 101", 12, "warn", 700, "end")
    # 로그 시작 경계
    bx = X0 + 2 * (SW + SG) - SG / 2
    s.add(f'<line x1="{bx}" y1="50" x2="{bx}" y2="124" style="stroke:{V["sub"]}" stroke-width="1.6" '
          f'stroke-dasharray="5 4"/>')
    s.text(bx + 8, 64, "로그 시작 200", 12, "sub", 700)
    # reset 위치 (아래)
    ex = X0 + 2 * (SW + SG) + 6
    lx = X0 + 4 * (SW + SG) - SG / 2
    s.arrow([(ex, 150), (ex, 122)], "ok", sw=1.6)
    s.text(ex - 4, 172, "earliest: 200부터", 12, "ok", 700, "start")
    s.arrow([(lx, 150), (lx, 122)], "bad", sw=1.6)
    s.text(lx + 4, 172, "latest: 400부터", 12, "bad", 700, "end")
    return s.render()


FIGS = {
    "v2-delivery-map": fig_map,
    "v2-delivery-send-callback": fig_send_callback,
    "v2-delivery-outbox": fig_outbox,
    "v2-delivery-acks": fig_acks,
    "v2-delivery-unclean": fig_unclean,
    "v2-delivery-commit": fig_commit,
    "v2-delivery-retention": fig_retention,
}
