"""v2-delivery/exactly-once 그림. 여백은 svgkit 규칙. 그림 폭은 760 이하."""
from svgkit import V, Svg, chip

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


# ------------------------------------------------------------- (1) 멱등 프로듀서
ROW_H, ROW_GAP = 56, 8


def idem_row(s, i, title, color, send, logs, note=None):
    y = 28 + i * (ROW_H + ROW_GAP)
    s.rect(20, y, 700, ROW_H, "soft", "line", 1.1, 10)
    s.badge(42, y + ROW_H / 2, str(i + 1), color)
    s.text(62, y + ROW_H / 2 + 4.5, title, 13, "ink", 700)
    lab, sc = send
    chip(s, 196, y + 13, 116, lab, "panel", sc, size=12)
    if sc == "bad":   # 응답은 로그 쪽에서 프로듀서로 오다가 사라짐
        s.arrow([(352, y + 28), (316, y + 28)], sc, dash=True, sw=1.6)
    else:
        s.arrow([(316, y + 28), (352, y + 28)], sc, sw=1.6)
    for k, (t, kind) in enumerate(logs):
        f, st, tc = {"old": ("panel", "line", "ink"), "new": ("okbg", "ok", "ink"),
                     "dup": ("badbg", "bad", "bad")}[kind]
        chip(s, 360 + k * 66, y + 13, 58, t, f, st, tc, size=12)
    if note:
        t, c = note
        s.text(360 + len(logs) * 66 + 4, y + 33, t, 12, c, 700)


def fig_idempotent():
    s = Svg(0, 0, "멱등 프로듀서가 재전송을 거르는 과정")
    s.text(196, 16, "프로듀서 (PID 42)", 12, "sub", 700)
    s.text(360, 16, "파티션 로그", 12, "sub", 700)
    idem_row(s, 0, "seq 7 보냄", "acc", ("배치 seq 7", "acc"),
             [("seq 5", "old"), ("seq 6", "old"), ("seq 7", "new")])
    idem_row(s, 1, "응답 유실", "bad", ("응답 못 받음", "bad"),
             [("seq 5", "old"), ("seq 6", "old"), ("seq 7", "old")])
    idem_row(s, 2, "seq 7 재전송", "ok", ("배치 seq 7", "acc"),
             [("seq 5", "old"), ("seq 6", "old"), ("seq 7", "old")], ("이미 있음 → 성공만 응답", "ok"))
    idem_row(s, 3, "멱등을 끄면", "warn", ("배치 (seq 없음)", "acc"),
             [("5", "old"), ("6", "old"), ("7", "old"), ("7 다시", "dup")], ("중복 저장", "bad"))
    return s.render()


# ------------------------------------------------------------- (2) inbox 흐름
def fig_inbox():
    s = Svg(0, 0, "inbox 패턴의 흐름")
    names = ("Kafka", "컨슈머", "DB: inbox", "DB: 정산")
    COLS, W, X1 = (176, 300, 424, 548, 672), 114, 736
    ys, bottom = lanes(s, names, X1)
    topic, cons, inbox, sett = names

    def at(col, lane, label, fill="panel", stroke="line", tcolor="ink", dash=None):
        chip(s, COLS[col] - W / 2, ys[lane], W, label, fill, stroke, tcolor, size=12, dash=dash)

    # 1 poll
    at(0, topic, "이벤트")
    at(0, cons, "poll", "accbg", "acc")
    s.arrow([(COLS[0], ys[topic] + 32), (COLS[0], ys[cons] - 2)], "acc", sw=1.4)
    # 2 BEGIN + event_id INSERT
    at(1, cons, "BEGIN", "accbg", "acc")
    at(1, inbox, "event_id INSERT")
    s.arrow([(COLS[1], ys[cons] + 32), (COLS[1], ys[inbox] - 2)], "acc", sw=1.4)
    # 3 1건이면 반영 / 0건이면 건너뜀
    at(2, sett, "1건 → 정산 반영", "okbg", "ok")
    at(2, inbox, "0건 → 건너뜀", "panel", "warn", "warn", "5 4")
    s.arrow([(COLS[1] + 40, ys[inbox] + 32), (COLS[1] + 40, ys[sett] + 15), (COLS[2] - W / 2 - 4, ys[sett] + 15)],
            "ok", sw=1.4)
    # 4 COMMIT
    at(3, cons, "COMMIT", "accbg", "acc")
    # 5 오프셋 커밋
    at(4, cons, "오프셋 커밋", "panel", "line", "sub")
    s.arrow([(COLS[4], ys[cons] - 2), (COLS[4], ys[topic] + 32)], "sub", dash=True, sw=1.4)
    for i, c in enumerate(COLS):
        s.badge(c, TOP - 18, str(i + 1), "ok" if i == 2 else "acc")
    time_axis(s, 130, X1 - 10, bottom + 16)
    return s.render()


# ------------------------------------------------------------- (3) 트랜잭션: 읽고-처리하고-쓰기
def fig_txn():
    s = Svg(0, 0, "트랜잭션으로 결과와 오프셋을 한 번에 커밋")
    names = ("앱 (트랜잭션 프로듀서)", "트랜잭션 코디네이터", "출력 토픽", "__consumer_offsets")
    COLS, W, X1 = (232, 340, 448, 556, 664), 98, 724
    ys, bottom = lanes(s, names, X1)
    app, co, out, off = names

    def at(col, lane, label, fill="panel", stroke="line", tcolor="ink", dash=None):
        chip(s, COLS[col] - W / 2, ys[lane], W, label, fill, stroke, tcolor, size=12, dash=dash)

    at(0, app, "begin", "accbg", "acc")
    at(1, app, "결과 send", "accbg", "acc")
    at(2, app, "오프셋 전달", "accbg", "acc")
    at(3, app, "commit", "accbg", "acc")
    at(3, co, "커밋 준비 기록")
    at(1, out, "결과", "panel", "acc", "sub", "5 4")
    at(2, off, "오프셋", "panel", "acc", "sub", "5 4")
    at(4, out, "커밋 마커", "okbg", "ok")
    at(4, off, "커밋 마커", "okbg", "ok")
    s.arrow([(COLS[1], ys[app] + 32), (COLS[1], ys[out] - 2)], "acc", sw=1.4)
    s.arrow([(COLS[2], ys[app] + 32), (COLS[2], ys[off] - 2)], "acc", sw=1.4)
    s.arrow([(COLS[3], ys[app] + 32), (COLS[3], ys[co] - 2)], "acc", sw=1.4)
    # 코디네이터 → 등록된 파티션에 마커
    s.arrow([(COLS[3] + W / 2 + 2, ys[co] + 15), (COLS[4], ys[co] + 15), (COLS[4], ys[out] - 2)], "ok", sw=1.4)
    s.arrow([(COLS[3] + 30, ys[co] + 32), (COLS[3] + 30, ys[off] + 15), (COLS[4] - W / 2 - 4, ys[off] + 15)],
            "ok", sw=1.4)
    for i, c in enumerate(COLS):
        s.badge(c, TOP - 18, str(i + 1), "ok" if i == 4 else "acc")
    yb = bottom + 16
    time_axis(s, 180, X1 - 10, yb)
    # 범례
    ly = yb + 34
    s.rect(34, ly, 22, 14, "panel", "acc", 1.4, 3, "5 4")
    s.text(64, ly + 12, "커밋 전 (read_committed로는 안 보임)", 12, "sub", 600)
    s.rect(330, ly, 22, 14, "okbg", "ok", 1.4, 3)
    s.text(360, ly + 12, "커밋 마커 (함께 보이게 됨)", 12, "sub", 600)
    return s.render()



# ------------------------------------------------------------- (4) LSO
def fig_lso():
    s = Svg(0, 0, "열린 트랜잭션이 막는 LSO")
    s.rect(20, 20, 700, 196, "soft", "line", 1.2, 12)
    s.text(36, 106, "파티션 로그", 13, "ink", 700)
    X0, CW_, CG = 150, 48, 6
    cells = (("T1", "ok"), ("T1", "ok"), ("C", "ok"), ("T2", "open"), ("일반", "ok"),
             ("T2", "open"), ("일반", "ok"), ("T2", "open"), ("일반", "ok"))
    for i, (lab, k) in enumerate(cells):
        x = X0 + i * (CW_ + CG)
        if k == "ok":
            s.rect(x, 84, CW_, 34, "okbg", "ok", 1.3, 5)
            s.text(x + CW_ / 2, 106, lab, 12, "ink", 700, "middle")
        else:
            s.rect(x, 84, CW_, 34, "panel", "acc", 1.3, 5, "5 4")
            s.text(x + CW_ / 2, 106, lab, 12, "sub", 700, "middle")
        s.text(x + CW_ / 2, 74, str(i), 12, "sub", 600, "middle")
    lx = X0 + 3 * (CW_ + CG) - CG / 2
    ex = X0 + 9 * (CW_ + CG) - CG / 2
    s.arrow([(lx, 152), (lx, 122)], "warn", sw=1.6)
    s.text(lx, 172, "LSO 3", 12, "warn", 700, "middle")
    s.text(lx, 190, "read_committed는 여기 앞까지", 12, "warn", 700, "middle")
    s.arrow([(ex, 152), (ex, 122)], "sub", sw=1.6)
    s.text(ex, 172, "읽을 수 있는 끝 9", 12, "sub", 700, "end")
    s.text(ex, 190, "read_uncommitted는 여기까지", 12, "sub", 700, "end")
    ly = 236
    s.rect(34, ly, 22, 14, "okbg", "ok", 1.4, 3)
    s.text(64, ly + 12, "끝난 트랜잭션 T1 · 일반 레코드 (C = 커밋 마커)", 12, "sub", 600)
    s.rect(420, ly, 22, 14, "panel", "acc", 1.4, 3, "5 4")
    s.text(450, ly + 12, "열린 트랜잭션 T2", 12, "sub", 600)
    return s.render()


FIGS = {
    "v2-delivery-idempotent": fig_idempotent,
    "v2-delivery-inbox": fig_inbox,
    "v2-delivery-txn": fig_txn,
    "v2-delivery-lso": fig_lso,
}
