"""v2-join/join 그림. 여백은 svgkit 규칙."""
from svgkit import V, Svg, chip, legend  # noqa: F401


# ------------------------------------------------------------- (1) 조인이 상태를 쌓는 이유
def fig_join_state():
    s = Svg(0, 0, "조인 서브태스크의 대기 상태")
    # 입력
    s.text(20, 44, "클릭 스트림", 12.5, "sub", 700)
    for i, k in enumerate(("상품 A", "상품 B", "상품 A")):
        chip(s, 20 + i * 66, 56, 58, k, "accbg", "acc", size=12)
    s.text(20, 174, "주문 스트림", 12.5, "sub", 700)
    for i, k in enumerate(("상품 C", "상품 A")):
        chip(s, 20 + i * 66, 186, 58, k, "warnbg", "warn", size=12)
    s.arrow([(222, 71), (264, 100)], "acc")
    s.arrow([(156, 201), (264, 176)], "warn")
    # 조인 서브태스크
    s.rect(270, 20, 352, 240, "tm", "sub", 1.4, 14)
    s.text(286, 44, "조인 서브태스크 (키별 상태)", 12.5, "sub", 700)
    s.rect(286, 60, 160, 184, "panel", "acc", 1.5, 10)
    s.text(300, 84, "클릭 대기", 13, "ink", 700)
    s.rect(454, 60, 160, 184, "panel", "warn", 1.5, 10)
    s.text(468, 84, "주문 대기", 13, "ink", 700)
    for i, (k, v, hit) in enumerate((("상품 A", "2건", True), ("상품 B", "1건", False))):
        y = 100 + i * 40
        s.rect(298, y, 136, 30, "okbg" if hit else "soft", "ok" if hit else "line", 1.3, 6)
        s.text(310, y + 20, k, 12.5, "ink", 700)
        s.text(422, y + 20, v, 12, "sub", 600, "end")
    for i, (k, v, hit) in enumerate((("상품 A", "1건", True), ("상품 C", "1건", False))):
        y = 100 + i * 40
        s.rect(466, y, 136, 30, "okbg" if hit else "soft", "ok" if hit else "line", 1.3, 6)
        s.text(478, y + 20, k, 12.5, "ink", 700)
        s.text(590, y + 20, v, 12, "sub", 600, "end")
    s.text(366, 214, "…", 16, "sub", 700, "middle")
    s.text(534, 214, "…", 16, "sub", 700, "middle")
    # 결과
    s.arrow([(624, 115), (650, 115)], "ok")
    chip(s, 656, 92, 92, "결과 2건", "okbg", "ok", h=46)
    # 번호
    s.badge(243, 138, "1", "acc")
    s.badge(637, 94, "2", "ok")
    s.badge(366, 232, "3", "bad")
    s.badge(534, 232, "3", "bad")
    return s.render()


# ------------------------------------------------------------- (2) 조인 종류별로 상태에 남는 것
def fig_join_kinds():
    s = Svg(0, 0, "조인 종류별로 상태에 남는 것")
    X0, X1 = 176, 740          # 시간축: 왼쪽 = 과거, 오른쪽 = 지금
    rows = [
        ("일반 조인", [(X0, X1, "badbg", "bad", "양쪽 전부 계속 쌓임")]),
        ("일반 조인 + TTL", [(X0, 500, "panel", "line", "TTL 지나 지워짐"), (508, X1, "warnbg", "warn", "최근 TTL만큼")]),
        ("구간 조인", [(X0, 600, "panel", "line", "워터마크가 지나 지워짐"), (608, X1, "okbg", "ok", "구간만")]),
        ("윈도우 조인", [(X0, 560, "panel", "line", "닫힌 윈도우는 지워짐"), (568, X1, "okbg", "ok", "안 닫힌 윈도우만")]),
    ]
    for i, (name, bands) in enumerate(rows):
        y = 20 + i * 52
        s.rect(20, y, X1 + 12 - 20, 42, "soft", "line", 1.1, 10)
        s.text(34, y + 26, name, 12.5, "ink", 700)
        for x0, x1, f, st, t in bands:
            s.rect(x0, y + 7, x1 - x0, 28, f, st, 1.3, 6, None if f != "panel" else "4 3")
            s.text((x0 + x1) / 2, y + 25.5, t, 12, "ink" if f != "panel" else "sub", 700, "middle")
    # temporal
    y = 20 + 4 * 52
    s.rect(20, y, X1 + 12 - 20, 42, "soft", "line", 1.1, 10)
    s.text(34, y + 26, "temporal 조인", 12.5, "ink", 700)
    s.text(X0 + 8, y + 25.5, "차원 버전과 대기 레코드", 12, "sub", 700)
    for j, t in enumerate(("상품 A v1", "상품 A v2")):
        s.rect(X1 - 362 + j * 112, y + 7, 104, 28, "okbg", "ok", 1.3, 6)
        s.text(X1 - 310 + j * 112, y + 25.5, t, 12, "ink", 700, "middle")
    s.rect(X1 - 138, y + 7, 138, 28, "warnbg", "warn", 1.3, 6)
    s.text(X1 - 69, y + 25.5, "결과 대기 주문", 12, "ink", 700, "middle")
    # lookup
    y = 20 + 5 * 52
    s.rect(20, y, X1 + 12 - 20, 42, "soft", "line", 1.1, 10)
    s.text(34, y + 26, "lookup 조인", 12.5, "ink", 700)
    s.text(X0 + 8, y + 25.5, "상태 없음", 12, "sub", 700)
    s.rect(X1 - 150, y + 7, 150, 28, "panel", "acc", 1.3, 6)
    s.text(X1 - 75, y + 25.5, "외부 테이블 조회", 12, "acc", 700, "middle")
    yb = 20 + 6 * 52 + 8
    s.arrow([(X0, yb), (X1, yb)], "sub", sw=1.4)
    s.text(X0, yb + 22, "과거", 12, "sub", 600)
    s.text(X1, yb + 22, "지금", 12, "sub", 600, "end")
    return s.render()


# ------------------------------------------------------------- (3) 막히는 곳
def wm(s, x, y0, y1):
    s.add(f'<line x1="{x}" y1="{y0}" x2="{x}" y2="{y1}" style="stroke:{V["warn"]}" stroke-width="2" stroke-dasharray="5 4"/>')


def fig_wm_stall():
    s = Svg(0, 0, "워터마크가 멈출 때")
    # 구간 조인 줄
    s.text(20, 30, "구간 조인", 12.5, "ink", 700)
    s.text(20, 50, "워터마크 (쉬는 파티션 때문에 멈춤)", 12, "warn", 700)
    wm(s, 60, 58, 110)
    for i in range(6):
        s.rect(80 + i * 42, 66, 34, 26, "badbg", "bad", 1.2, 4)
    s.text(195, 116, "워터마크가 안 와 못 지운 상태", 12, "bad", 700, "middle")
    s.rect(340, 66, 110, 26, "okbg", "ok", 1.3, 4)
    s.text(395, 84, "구간 안", 12, "ok", 700, "middle")
    # temporal 조인 줄
    s.text(20, 160, "temporal 조인", 12.5, "ink", 700)
    s.text(20, 192, "주문", 12, "sub", 700)
    s.text(20, 252, "상품 가격", 12, "sub", 700)
    s.rect(200, 236, 60, 24, "okbg", "ok", 1.2, 4)
    s.text(230, 253, "변경", 12, "ok", 700, "middle")
    s.rect(186, 172, 280, 36, "warnbg", "warn", 1.2, 6, "4 3")
    for i in range(7):
        s.rect(96 + i * 52, 178, 40, 24, "accbg", "acc", 1.2, 4)
    s.text(331, 226, "결과 대기", 12, "warn", 700, "middle")
    wm(s, 186, 214, 290)
    s.text(272, 286, "상품 가격 워터마크 (멈춤)", 12, "warn", 700)
    s.arrow([(20, 306), (700, 306)], "sub", sw=1.3)
    s.text(20, 326, "과거", 12, "sub", 600)
    s.text(700, 326, "지금", 12, "sub", 600, "end")
    return s.render()


def fig_window_burst():
    s = Svg(0, 0, "윈도우가 닫힐 때")
    for i, bx in enumerate((30, 190, 350)):
        s.rect(bx, 40, 152, 26, "accbg", "acc", 1.2, 5)
        s.text(bx + 76, 58, f"윈도우 {i + 1}", 12, "ink", 700, "middle")
        s.rect(bx + 134, 76, 18, 80, "warnbg", "warn", 1.3, 3)
    s.text(40, 122, "결과", 12, "warn", 700)
    chip(s, 540, 40, 110, "늦은 레코드", "badbg", "bad", h=26, size=12)
    s.arrow([(595, 68), (595, 112)], "bad", dash=True)
    s.text(595, 132, "버림", 12, "bad", 700, "middle")
    s.text(560, 30, "윈도우 1에 속함", 12, "sub", 600, "middle")
    s.arrow([(30, 176), (660, 176)], "sub", sw=1.3)
    s.text(30, 196, "과거", 12, "sub", 600)
    s.text(660, 196, "지금", 12, "sub", 600, "end")
    return s.render()


def fig_lookup_slow():
    s = Svg(0, 0, "외부 조회가 느릴 때")
    chip(s, 20, 70, 80, "소스", "panel", "line", h=40)
    for i in range(5):
        s.rect(130 + i * 26, 76, 20, 28, "badbg", "bad", 1.2, 3)
    s.text(182, 126, "버퍼 가득", 12, "bad", 700, "middle")
    chip(s, 290, 64, 150, "조인 서브태스크", "panel", "acc", h=52)
    s.arrow([(102, 90), (124, 90)], "sub")
    s.arrow([(262, 90), (286, 90)], "sub")
    s.arrow([(365, 118), (365, 136)], "ok")
    chip(s, 325, 140, 80, "결과", "okbg", "ok", h=32)
    chip(s, 580, 64, 160, "외부 DB", "badbg", "bad", h=52)
    s.arrow([(442, 76), (576, 76)], "acc", dash=True)
    s.arrow([(576, 104), (442, 104)], "bad", dash=True)
    s.text(509, 66, "레코드마다 조회", 12, "acc", 700, "middle")
    s.text(509, 126, "늦은 응답", 12, "bad", 700, "middle")
    s.arrow([(280, 152), (60, 152), (60, 114)], "bad", dash=True)
    s.text(170, 172, "백프레셔", 12, "bad", 700, "middle")
    return s.render()


def fig_hot_key():
    s = Svg(0, 0, "핫 키")
    for i, (k, hot) in enumerate((("상품 A", 1), ("상품 A", 1), ("상품 A", 1), ("상품 A", 1), ("상품 B", 0))):
        chip(s, 20, 30 + i * 34, 76, k, "warnbg" if hot else "accbg", "warn" if hot else "acc", h=26, size=12)
    for i, (name, busy) in enumerate((("서브태스크 0", 1), ("서브태스크 1", 0), ("서브태스크 2", 0))):
        yy = 36 + i * 52
        chip(s, 170, yy, 118, name, "badbg" if busy else "panel", "bad" if busy else "line", h=36, size=12)
        s.rect(304, yy + 8, 200 if busy else 34, 20, "badbg" if busy else "okbg", "bad" if busy else "ok", 1.2, 4)
    s.text(404, 30, "상태", 12, "bad", 700, "middle")
    s.arrow([(100, 43), (166, 42)], "warn")
    s.arrow([(100, 77), (166, 51)], "warn")
    s.arrow([(100, 111), (166, 60)], "warn")
    s.arrow([(100, 145), (166, 69)], "warn")
    s.arrow([(100, 179), (166, 108)], "acc")
    return s.render()


FIGS = {
    "v2-join-state": fig_join_state,
    "v2-join-kinds": fig_join_kinds,
    "v2-join-wm-stall": fig_wm_stall,
    "v2-join-window-burst": fig_window_burst,
    "v2-join-lookup-slow": fig_lookup_slow,
    "v2-join-hot-key": fig_hot_key,
}
