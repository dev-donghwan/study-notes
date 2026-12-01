"""v2-lifecycle/job-lifecycle 그림. 색은 CSS 변수라 페이지 다크 모드를 따른다.

예시 잡: 소스 → A → B → keyBy → C → 싱크
- 태스크 1 = 소스 · A · B (병렬도 2), 태스크 2 = C · 싱크 (병렬도 4)
- TM당 슬롯 2 → TM 2개, max-parallelism 128 → 서브태스크마다 키 그룹 32개
"""
from svgkit import V, Svg, chip, legend  # noqa: F401

# ------------------------------------------------------------------ 전체 지도 좌표
USER = (0, 30, 120, 40)
OPER = (200, 30, 150, 40)
JM = (0, 140, 496, 100)
JMIN = {"dispatcher": (12, 180, 150, 40, "Dispatcher"),
        "jobmaster": (173, 180, 150, 40, "JobMaster"),
        "rm": (334, 180, 150, 40, "ResourceManager")}
EXT = {"source": (540, 30, 140, 40, "소스"), "sink": (540, 80, 140, 40, "싱크"),
       "store": (540, 130, 140, 40, "상태 저장소"), "k8s": (540, 180, 140, 40, "쿠버네티스 API")}
TMS = {"tm1": (0, 290, 240, "TaskManager 1"), "tm2": (256, 290, 240, "TaskManager 2")}
SW = 105                   # 슬롯 폭. 높이는 상태 백엔드 칩 유무로 정한다
FULL = {("tm1", 0): [("소스·A·B 0", 1), ("C·싱크 0", 2)], ("tm1", 1): [("소스·A·B 1", 1), ("C·싱크 1", 2)],
        ("tm2", 0): [("C·싱크 2", 2)], ("tm2", 1): [("C·싱크 3", 2)]}
TASK = {1: ("accbg", "acc"), 2: ("okbg", "ok")}


def slots(k):
    tx, ty = TMS[k][:2]
    return [(tx + 10, ty + 34), (tx + 125, ty + 34)]


def slot_h(state):
    return 140 if state else 110


def tm_h(state):
    return 34 + slot_h(state) + 12


def draw_map(s, hl=(), tm="full", state=False, absent=()):
    """hl: 강조할 요소 키. tm: full(서브태스크 배치됨) · empty(아직 없음). state: 상태 백엔드 칩."""
    focus = bool(hl)
    SH, TH = slot_h(state), tm_h(state)

    def op(k):
        return 1 if (not focus or k in hl) else 0.35

    s.zone([USER[:4], OPER[:4]], "배포 · 관리", "soft", top=30)
    s.zone([JM] + [(x, y, w, TH) for x, y, w, _ in TMS.values()], "Flink 클러스터 (application 모드)", "accbg")
    s.zone([v[:4] for v in EXT.values()], "외부 시스템", "okbg", top=30)

    for k, box, label in (("user", USER, "사용자"), ("operator", OPER, "Flink Operator")):
        x, y, w, h = box
        s.rect(x, y, w, h, "soft", "warn" if focus and k in hl else "line", 2.4 if focus and k in hl else 1.3, 8, op=op(k))
        s.text(x + w / 2, y + 25, label, 13, "ink", 700, "middle", op=op(k))
    for k, (x, y, w, h, label) in EXT.items():
        s.rect(x, y, w, h, "soft", "warn" if focus and k in hl else "line", 2.4 if focus and k in hl else 1.3, 8, op=op(k))
        s.text(x + w / 2, y + 25, label, 13, "ink", 700, "middle", op=op(k))

    jm_on = (not focus) or "jm" in hl or any(k in hl for k in JMIN)
    x, y, w, h = JM
    s.rect(x, y, w, h, "warnbg", "warn" if jm_on else "line", 1.6, 12, op=1 if jm_on else 0.35)
    s.text(x + 14, y + 24, "JobManager (파드)", 13.5, "ink", 700, op=1 if jm_on else 0.35)
    for k, (bx, by, bw, bh, label) in JMIN.items():
        if k in absent:      # 아직 없는 구성 요소 = 빈 점선
            s.add(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="8" fill="none" '
                  f'style="stroke:{V["sub"]}" stroke-width="1.3" stroke-dasharray="6 5"/>')
            s.text(bx + bw / 2, by + 25, label + " (아직 없음)", 12, "sub", 600, "middle")
            continue
        s.rect(bx, by, bw, bh, "panel", "warn" if focus and k in hl else "line", 2.4 if focus and k in hl else 1.3, 8, op=op(k))
        s.text(bx + bw / 2, by + 25, label, 12.5, "ink", 700, "middle", op=op(k))

    for k, (tx, ty, tw, label) in TMS.items():
        th = TH
        if tm == "empty":
            s.add(f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="12" fill="none" '
                  f'style="stroke:{V["sub"]}" stroke-width="1.6" stroke-dasharray="8 6" opacity="0.8"/>')
            s.text(tx + 14, ty + 24, label, 13, "sub", 700)
            s.text(tx + tw / 2, ty + th / 2 + 10, "아직 없음", 13, "sub", 600, "middle")
            continue
        s.rect(tx, ty, tw, th, "tm", "warn" if focus and k in hl else "sub", 2.4 if focus and k in hl else 1.4, 12, op=op(k))
        s.text(tx + 14, ty + 24, label + " (파드)", 13, "ink", 700, op=op(k))
        for i, (sx, sy) in enumerate(slots(k)):
            s.rect(sx, sy, SW, SH, "panel", "sub", 1.1, 8, "5 4", op=op(k))
            s.text(sx + 8, sy + 17, f"슬롯 {i}", 12, "sub", 600, op=op(k))
            for j, (name, t) in enumerate(FULL[(k, i)]):
                f, c = TASK[t]
                cy = sy + 26 + j * 42
                s.rect(sx + 6, cy, SW - 12, 32, f, c, 1.4, 6, op=op(k))
                s.text(sx + SW / 2, cy + 21, name, 12, "ink", 600, "middle", op=op(k))
                if state and t == 2:      # C의 키별 상태만 그린다
                    s.rect(sx + 6, cy + 40, SW - 12, 26, "panel", "ok", 1.2, 13, op=op(k))
                    s.text(sx + SW / 2, cy + 58, "상태 백엔드", 12, "ok", 600, "middle", op=op(k))


def task_legend(s):
    legend(s, [("태스크 1: 소스 · A · B (병렬도 2)", "accbg", "acc"),
               ("태스크 2: C · 싱크 (병렬도 4)", "okbg", "ok")])


# ------------------------------------------------------------------ 1장 전체 지도
def fig_overview():
    s = Svg(0, 0, "잡이 뜨는 과정 전체 지도")
    draw_map(s)
    s.arrow([(122, 50), (196, 50)])
    s.arrow([(275, 72), (275, 136)], "warn")
    s.badge(293, 112, "1")
    s.badge(250, 160, "2")
    s.arrow([(486, 200), (536, 200)], "warn")
    s.arrow([(610, 222), (610, 474), (120, 474), (120, 450)], "warn")
    s.arrow([(376, 474), (376, 450)], "warn")
    s.badge(628, 340, "3")
    s.arrow([(228, 222), (150, 286)], "warn")
    s.arrow([(268, 222), (346, 286)], "warn")
    s.badge(248, 264, "4")
    task_legend(s)
    return s.render()


# ------------------------------------------------------------------ 2장 제출
def fig_submit():
    s = Svg(0, 0, "잡 제출")
    draw_map(s, hl=("user", "operator", "dispatcher", "k8s", "store"), tm="empty", absent=("jobmaster",))
    s.arrow([(122, 50), (196, 50)], "warn")
    s.badge(160, 32, "1")
    s.arrow([(275, 72), (275, 136)], "warn")
    s.badge(293, 112, "2")
    s.badge(196, 160, "3")
    # ④ HA를 켠 경우만: ConfigMap은 쿠버네티스 API로, 데이터는 상태 저장소로 (점선)
    s.arrow([(498, 150), (536, 150)], "warn", dash=True)
    s.arrow([(498, 166), (518, 166), (518, 196), (536, 196)], "warn", dash=True)
    s.badge(472, 160, "4")
    return s.render()


# ------------------------------------------------------------------ 3장 예시 잡
def fig_code():
    s = Svg(0, 0, "예시 잡의 연산자")
    xs = {"소스": 34, "A": 124, "B": 214, "C": 354, "싱크": 444}
    for n, x in xs.items():
        node(s, x, 30, n, "acc" if x < 300 else "ok", "accbg" if x < 300 else "okbg")
        s.text(x, 78, "×2" if x < 300 else "×4", 12, "acc" if x < 300 else "ok", 700, "middle")
    for a, b in (("소스", "A"), ("A", "B"), ("C", "싱크")):
        s.arrow([(xs[a] + 26, 30), (xs[b] - 28, 30)])
    s.arrow([(xs["B"] + 26, 30), (xs["C"] - 28, 30)], "warn", sw=2.6)
    s.text(284, 18, "keyBy", 12.5, "warn", 700, "middle")
    legend(s, [("병렬도 2", "accbg", "acc"), ("병렬도 4 (기본)", "okbg", "ok")])
    return s.render()


# ------------------------------------------------------------------ 4장 체이닝
def node(s, x, y, label, c="sub", f="panel"):
    s.add(f'<circle cx="{x}" cy="{y}" r="24" style="fill:{V[f]};stroke:{V[c]}" stroke-width="1.8"/>')
    s.text(x, y + 5, label, 13, "ink", 700, "middle")


def fig_jobgraph():
    s = Svg(0, 0, "잡 그래프와 체이닝")
    xs = {"소스": 34, "A": 124, "B": 214, "C": 354, "싱크": 444}
    s.text(0, 14, "작성한 코드 (연산자)", 13, "ink", 700)
    for n, x in xs.items():
        node(s, x, 64, n)
    for a, b in (("소스", "A"), ("A", "B"), ("C", "싱크")):
        s.arrow([(xs[a] + 26, 64), (xs[b] - 28, 64)])
    s.arrow([(xs["B"] + 26, 64), (xs["C"] - 28, 64)], "warn", sw=2.6)
    s.text(284, 52, "keyBy", 12.5, "warn", 700, "middle")
    s.arrow([(240, 98), (240, 140)], "acc", sw=2.4)
    s.text(254, 125, "체이닝", 12.5, "acc", 700)
    s.rect(0, 156, 248, 80, "accbg", "acc", 2, 40)
    s.rect(320, 156, 158, 80, "okbg", "ok", 2, 40)
    for n in ("소스", "A", "B"):
        node(s, xs[n], 196, n, "acc")
    for n in ("C", "싱크"):
        node(s, xs[n], 196, n, "ok")
    for a, b in (("소스", "A"), ("A", "B"), ("C", "싱크")):
        s.add(f'<line x1="{xs[a] + 24}" y1="196" x2="{xs[b] - 24}" y2="196" style="stroke:{V["sub"]}" stroke-width="2"/>')
    s.arrow([(250, 196), (316, 196)], "warn", sw=2.6)
    s.text(124, 260, "태스크 1", 12.5, "acc", 700, "middle")
    s.text(399, 260, "태스크 2", 12.5, "ok", 700, "middle")

    # 오른쪽: 복제본끼리 잇는 모양
    def dot(x, y, f, c):
        s.add(f'<circle cx="{x}" cy="{y}" r="10" style="fill:{V[f]};stroke:{V[c]}" stroke-width="1.6"/>')

    s.rect(504, 0, 200, 116, "soft", "line", 1.3, 12)
    s.text(518, 22, "forward → 묶임", 12.5, "acc", 700)
    for y in (54, 92):
        dot(548, y, "accbg", "acc")
        dot(660, y, "accbg", "acc")
        s.arrow([(560, y), (646, y)], "acc")
    s.rect(504, 128, 200, 160, "soft", "line", 1.3, 12)
    s.text(518, 150, "keyBy → 끊김", 12.5, "warn", 700)
    for y1 in (196, 240):
        dot(548, y1, "accbg", "acc")
        for y2 in (172, 204, 236, 268):
            s.add(f'<line x1="559" y1="{y1}" x2="649" y2="{y2}" style="stroke:{V["warn"]}" '
                  f'stroke-width="1.3" opacity="0.7"/>')
    for y2 in (172, 204, 236, 268):
        dot(660, y2, "okbg", "ok")
    return s.render()


# ------------------------------------------------------------------ 5장 실행 그래프
def fig_execgraph():
    s = Svg(0, 0, "실행 그래프")
    chip(s, 0, 0, 190, "태스크 1 × 병렬도 2", "accbg", "acc", h=32, size=12.5)
    s.arrow([(192, 16), (366, 16)], "warn")
    s.text(279, 8, "keyBy", 12, "warn", 700, "middle")
    chip(s, 370, 0, 180, "태스크 2 × 병렬도 4", "okbg", "ok", h=32, size=12.5)
    L = [(150, 0), (270, 1)]
    for cy, i in L:
        s.rect(0, cy - 26, 190, 52, "accbg", "acc", 1.6, 10)
        s.text(95, cy - 4, f"태스크 1 · 서브태스크 {i}", 12.5, "ink", 700, "middle")
        s.text(95, cy + 16, "소스 → A → B", 12, "sub", 600, "middle")
    R = [(90, 0), (160, 1), (230, 2), (300, 3)]
    for cy, i in R:
        s.rect(370, cy - 26, 180, 52, "okbg", "ok", 1.6, 10)
        s.text(460, cy - 4, f"태스크 2 · 서브태스크 {i}", 12.5, "ink", 700, "middle")
        s.text(460, cy + 16, "C → 싱크", 12, "sub", 600, "middle")
        chip(s, 562, cy - 15, 150, f"키 그룹 {i * 32} ~ {i * 32 + 31}", "panel", "ok", "ok", h=30, size=12)
    for ly, _ in L:
        for ry, _ in R:
            s.add(f'<line x1="192" y1="{ly}" x2="366" y2="{ry}" style="stroke:{V["warn"]}" '
                  f'stroke-width="1.4" opacity="0.55"/>')
    return s.render()


# ------------------------------------------------------------------ 6장 슬롯
def fig_relation():
    s = Svg(0, 0, "TaskManager, 슬롯, 서브태스크")
    s.rect(0, 0, 520, 318, "tm", "sub", 1.6, 14)
    s.text(16, 26, "TaskManager 1  =  파드 하나  =  JVM 프로세스 하나", 13.5, "ink", 700)
    for i, x in enumerate((14, 268)):
        s.rect(x, 42, 238, 190, "panel", "sub", 1.2, 10, "6 4")
        s.text(x + 12, 62, f"슬롯 {i}", 12.5, "sub", 700)
        for j, (name, f, c) in enumerate(((f"소스·A·B 서브태스크 {i}", "accbg", "acc"),
                                         (f"C·싱크 서브태스크 {i}", "okbg", "ok"))):
            y = 74 + j * 78
            s.rect(x + 12, y, 214, 66, f, c, 1.6, 8)
            s.text(x + 24, y + 26, name, 12.5, "ink", 700)
            s.text(x + 24, y + 48, "스레드 1개", 12, "sub", 600)
        s.rect(x, 244, 238, 28, "warnbg", "warn", 1.2, 6)
        s.text(x + 119, 263, f"Managed Memory ½ (슬롯 {i} 몫)", 12, "warn", 700, "middle")
    s.rect(14, 280, 492, 28, "soft", "line", 1.2, 6)
    s.text(260, 299, "JVM Heap · CPU: 슬롯끼리 같이 씀", 12, "sub", 700, "middle")
    return s.render()


# ------------------------------------------------------------------ 7장 자원 확보
def fig_resources():
    s = Svg(0, 0, "자원 확보 순서")
    lanes = {"jm": (110, "JobMaster", "warn", 52), "rm": (290, "ResourceManager", "warn", 52),
             "k8s": (470, "쿠버네티스 API", "sub", 52), "tm": (650, "TaskManager", "sub", 209)}
    end = 384
    for x, name, c, y0 in lanes.values():
        if y0 == 52:
            chip(s, x - 75, 10, 150, name, "warnbg" if c == "warn" else "soft", c, h=36, size=12.5)
        s.add(f'<line x1="{x}" y1="{y0}" x2="{x}" y2="{end}" style="stroke:{V["line"]}" stroke-width="2" '
              f'stroke-dasharray="5 5"/>')
    x = lanes["tm"][0]
    chip(s, x - 75, 183, 150, "TaskManager × 2", "soft", "sub", h=26, size=12.5)

    def step(n, y, a, b, label, color="warn", dash=False, lx=None, xe=None):
        xa, xb = lanes[a][0], lanes[b][0]
        d = 4 if xb > xa else -4
        s.arrow([(xa + d, y), (xe if xe is not None else xb - d, y)], color, dash)
        s.text(lx if lx is not None else (xa + xb) / 2, y - 8, label, 12, color, 700, "middle")
        s.badge(20, y, str(n), color)

    step(1, 96, "jm", "rm", "슬롯 4개 필요")
    step(2, 146, "rm", "k8s", "TM 파드 2개 요청")
    step(3, 196, "k8s", "tm", "파드 생성", "sub", lx=520, xe=571)
    step(4, 256, "tm", "rm", "등록 · 슬롯 보고", "acc", True, lx=380)
    step(5, 306, "rm", "tm", "슬롯 할당", "acc", True, lx=380)
    step(6, 356, "tm", "jm", "슬롯 제공", "acc", True, lx=200)
    return s.render()


# ------------------------------------------------------------------ 8장 배치
def fig_deploy():
    s = Svg(0, 0, "서브태스크 배치")
    draw_map(s, hl=("jobmaster", "tm1", "tm2"), state=True)
    s.arrow([(228, 222), (150, 286)], "warn")
    s.arrow([(268, 222), (346, 286)], "warn")
    s.badge(248, 264, "1")
    yb = TMS["tm1"][1] + tm_h(True)
    s.arrow([(120, yb + 2), (120, yb + 26), (376, yb + 26), (376, yb + 4)], "acc", dash=True)
    s.text(256, yb + 50, "네트워크", 12, "acc", 700, "middle")
    s.badge(202, yb + 46, "4", "acc")
    return s.render()


FIGS = {
    "v2-lifecycle-overview": fig_overview,
    "v2-lifecycle-submit": fig_submit,
    "v2-lifecycle-code": fig_code,
    "v2-lifecycle-jobgraph": fig_jobgraph,
    "v2-lifecycle-execgraph": fig_execgraph,
    "v2-lifecycle-relation": fig_relation,
    "v2-lifecycle-resources": fig_resources,
    "v2-lifecycle-deploy": fig_deploy,
}
