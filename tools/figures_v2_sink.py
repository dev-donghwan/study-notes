"""v2-sink/sink-exactly-once 그림. 한 줄 = 한 순간인 장면 줄 그림. 여백은 svgkit 규칙."""
from svgkit import V, Svg, text_width


# ------------------------------------------------------------- 장면 그림 공통
# 한 줄 = 한 순간. 줄 위쪽에 번호 · 순간 이름, 아래쪽에 Flink(읽은 위치 · 상태) → 싱크 토픽(쓴 결과).
ROW_H, ROW_GAP, HEAD = 96, 12, 30
X0 = 20                      # 줄 배경 왼쪽
FL_X, FL_W = 36, 160         # Flink 상자
SK_X, SK_W, SK_GAP = 236, 112, 8   # 싱크 토픽 칩
ROW_W = SK_X + 3 * (SK_W + SK_GAP) - SK_GAP + 16 - X0


def board_head(s):
    s.text(FL_X, HEAD, "Flink (읽은 위치 · 상태)", 12.5, "sub", 700)
    s.text(SK_X, HEAD, "싱크 토픽 (바깥에 쓴 결과)", 12.5, "sub", 700)


def row_y(i):
    return HEAD + 14 + i * (ROW_H + ROW_GAP)


def board_row(s, i, title, flink, sink, color="acc"):
    """flink: (위 줄, 아래 줄, 색). sink: [(라벨, 모양)], 모양 = solid|new|pending|open|drop|dup."""
    y = row_y(i)
    s.rect(X0, y, ROW_W, ROW_H, "soft", "line", 1.1, 10)
    s.badge(FL_X + 10, y + 20, str(i + 1), color)
    s.text(FL_X + 30, y + 24.5, title, 13, "ink", 700)
    # Flink
    l1, l2, fc = flink
    by = y + 38
    s.rect(FL_X, by, FL_W, 46, "panel" if fc == "line" else fc + "bg", fc, 1.5, 8)
    s.text(FL_X + FL_W / 2, by + 19, l1, 12.5, "ink", 700, "middle")
    s.text(FL_X + FL_W / 2, by + 37, l2, 12, "sub", 600, "middle")
    s.arrow([(FL_X + FL_W + 4, by + 23), (SK_X - 6, by + 23)], "sub", sw=1.6)
    # 싱크 토픽
    style = {"solid": ("panel", "line", "ink", None), "new": ("okbg", "ok", "ink", None),
             "pending": ("panel", "acc", "sub", "5 4"), "open": ("panel", "acc", "acc", "5 4"),
             "drop": ("panel", "bad", "sub", "5 4"), "dup": ("badbg", "bad", "bad", None)}
    cy = by + 8
    for k, (t, kind) in enumerate(sink):
        f, st, tc, d = style[kind]
        x = SK_X + k * (SK_W + SK_GAP)
        s.rect(x, cy, SK_W, 30, f, st, 1.5, 6, d)
        s.text(x + SK_W / 2, cy + 19.5, t, 11.5, tc, 700, "middle")
        if kind == "drop":
            s.add(f'<line x1="{x + 6}" y1="{cy + 15}" x2="{x + SK_W - 6}" y2="{cy + 15}" style="stroke:{V["bad"]}" stroke-width="2"/>')


def board_legend(s, n, kinds):
    y = row_y(n) + 8
    items = {"solid": ("panel", "line", None, "보임"), "new": ("okbg", "ok", None, "보임 (새로 생김)"),
             "pending": ("panel", "acc", "5 4", "커밋 전 · 안 보임"), "drop": ("panel", "bad", "5 4", "롤백 · 안 보임"),
             "dup": ("badbg", "bad", None, "중복으로 보임")}
    x = X0
    for k in kinds:
        f, st, d, t = items[k]
        s.rect(x, y, 22, 14, f, st, 1.4, 3, d)
        s.text(x + 30, y + 12, t, 12, "sub", 600)
        x += 30 + text_width(t, 12, 600) + 28


# ------------------------------------------------------------- (1) 트랜잭션 없이 쓰면
def fig_no_txn():
    s = Svg(0, 0, "트랜잭션 없이 쓰면 생기는 중복")
    board_head(s)
    board_row(s, 0, "체크포인트 N", ("위치 100", "합계 100 · 저장 ✓", "acc"), [("~ 100 결과", "solid")])
    board_row(s, 1, "101 ~ 150 처리", ("위치 150", "합계 150", "line"),
              [("~ 100 결과", "solid"), ("101 ~ 150", "new")], "ok")
    board_row(s, 2, "장애 → N으로 복구", ("위치 100", "합계 100 (되돌아감)", "warn"),
              [("~ 100 결과", "solid"), ("101 ~ 150", "solid")], "warn")
    board_row(s, 3, "101 ~ 150 다시 처리", ("위치 150", "합계 150", "line"),
              [("~ 100 결과", "solid"), ("101 ~ 150", "solid"), ("101 ~ 150", "dup")], "bad")
    board_legend(s, 4, ("solid", "new", "dup"))
    return s.render()


# ------------------------------------------------------------- (2) 2단계 커밋 · 정상
def fig_2pc():
    s = Svg(0, 0, "2단계 커밋 정상 흐름")
    board_head(s)
    board_row(s, 0, "체크포인트 N", ("위치 100", "합계 100 · 저장 ✓", "acc"), [("~ 100 결과", "solid")])
    board_row(s, 1, "트랜잭션 T1 열기", ("위치 100", "합계 100", "line"),
              [("~ 100 결과", "solid"), ("T1 (비어 있음)", "open")])
    board_row(s, 2, "T1에 씀", ("위치 150", "합계 150", "line"),
              [("~ 100 결과", "solid"), ("T1: 101 ~ 150", "pending")])
    board_row(s, 3, "배리어 N+1 · 사전 커밋", ("N+1 저장: 위치 150", "합계 150 · T1 id", "acc"),
              [("~ 100 결과", "solid"), ("T1: 101 ~ 150", "pending"), ("T2 (비어 있음)", "open")])
    board_row(s, 4, "N+1 완료 → T1 커밋", ("위치 150", "합계 150", "line"),
              [("~ 100 결과", "solid"), ("T1: 101 ~ 150", "new"), ("T2 (비어 있음)", "open")], "ok")
    board_legend(s, 5, ("solid", "pending", "new"))
    return s.render()


# ------------------------------------------------------------- (3) 2단계 커밋 · 커밋 전에 죽으면
def fig_2pc_fail():
    s = Svg(0, 0, "2단계 커밋 중 장애")
    board_head(s)
    board_row(s, 0, "체크포인트 N", ("위치 100", "합계 100 · 저장 ✓", "acc"), [("~ 100 결과", "solid")])
    board_row(s, 1, "T1을 열고 쓰다가 장애", ("위치 150", "합계 150", "line"),
              [("~ 100 결과", "solid"), ("T1: 101 ~ 150", "pending")], "bad")
    board_row(s, 2, "N으로 복구 · T1 롤백", ("위치 100", "합계 100 (되돌아감)", "warn"),
              [("~ 100 결과", "solid"), ("T1: 101 ~ 150", "drop")], "warn")
    board_row(s, 3, "T1' 열고 다시 씀", ("위치 150", "합계 150", "line"),
              [("~ 100 결과", "solid"), ("T1: 101 ~ 150", "drop"), ("T1': 101 ~ 150", "pending")], "acc")
    board_row(s, 4, "N+1 완료 → T1' 커밋", ("위치 150", "합계 150", "line"),
              [("~ 100 결과", "solid"), ("T1: 101 ~ 150", "drop"), ("T1': 101 ~ 150", "new")], "ok")
    board_legend(s, 5, ("solid", "pending", "drop", "new"))
    return s.render()


FIGS = {"v2-sink-no-txn": fig_no_txn, "v2-sink-2pc": fig_2pc, "v2-sink-2pc-fail": fig_2pc_fail}
