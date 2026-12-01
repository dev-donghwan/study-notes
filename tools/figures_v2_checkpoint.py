"""v2-checkpoint/checkpoint 그림. 여백·크기는 svgkit 규칙을 따른다.

예시: 레코드 하나마다 1을 더하는 합계 잡. 체크포인트 N은 소스 위치 5 · 합계 5에서 찍힌다.
"""
from svgkit import V, Svg, chip, legend


def box(s, x, y, w, h, title, sub=None, fill="panel", stroke="line", sw=1.4, tcolor="ink"):
    s.rect(x, y, w, h, fill, stroke, sw, 8)
    if sub:
        s.text(x + w / 2, y + h / 2 - 4, title, 13, tcolor, 700, "middle")
        s.text(x + w / 2, y + h / 2 + 15, sub, 12, "sub", 600, "middle")
    else:
        s.text(x + w / 2, y + h / 2 + 5, title, 13, tcolor, 700, "middle")
    return (x, y, w, h)


def channel(s, x0, x1, y):
    """서브태스크 사이 버퍼 줄."""
    s.add(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" style="stroke:{V["line"]}" stroke-width="8" stroke-linecap="round"/>')


def rec(s, x, y, lab, kind="pre", w=38):
    """레코드 칩. kind: pre(배리어 앞) · post(배리어 뒤) · saved(체크포인트에 함께 저장)."""
    f, c, d = {"pre": ("accbg", "acc", None), "post": ("panel", "sub", "4 3"), "saved": ("okbg", "ok", None)}[kind]
    s.rect(x, y - 13, w, 26, f, c, 1.4, 5, d)
    s.text(x + w / 2, y + 4.5, lab, 12, "ink", 700, "middle")


def barrier(s, x, y, label="N", h=40):
    s.rect(x, y - h / 2, 8, h, "warn", "warn", 1, 2)
    if label:
        s.text(x + 4, y - h / 2 - 6, label, 12, "warn", 700, "middle")


def rec_legend(s, kinds, y=None):
    items = {"barrier": ("배리어 N", "warn", "warn"), "pre": ("배리어 앞 레코드", "accbg", "acc"),
             "post": ("배리어 뒤 레코드", "panel", "sub"), "saved": ("체크포인트에 함께 저장", "okbg", "ok"),
             "state": ("체크포인트 N에 저장한 상태", "okbg", "ok")}
    legend(s, [items[k] for k in kinds], y=y)


# ------------------------------------------------------------------ 배리어로 경계 자르기
def fig_barrier_stream():
    s = Svg(0, 0, "배리어 N이 연산자를 막 지난 순간")
    Y = 110

    def node(x, w, title, state, saved):
        s.rect(x, Y - 28, w, 56, "panel", "acc", 1.6, 8)
        s.text(x + w / 2, Y + 5, title, 13.5, "ink", 700, "middle")
        f_, c = ("okbg", "ok") if saved else ("soft", "line")
        s.rect(x, Y + 38, w, 28, f_, c, 1.6 if saved else 1.2, 14)
        s.text(x + w / 2, Y + 57, state, 12, "ok" if saved else "sub", 700, "middle")

    def tape(x, seq):
        pos = {}
        for it in seq:
            if it == "|":
                barrier(s, x, Y, "배리어 N", 52)
                x += 8 + 6
                continue
            kind = "post" if it.startswith("~") else "pre"
            lab = it.lstrip("~")
            rec(s, x, Y, lab, kind)
            pos[lab] = (x, x + 38)
            x += 38 + 6
        return x - 6, pos

    node(20, 116, "소스", "위치 5 저장", True)
    s.arrow([(138, Y), (156, Y)])
    x1, p1 = tape(160, ["~r9", "~r8", "~r7"])
    s.arrow([(x1 + 4, Y), (x1 + 22, Y)])
    ox = x1 + 26
    node(ox, 116, "연산자", "합계 5 저장", True)
    s.arrow([(ox + 118, Y), (ox + 136, Y)])
    x2, p2 = tape(ox + 140, ["~r6", "|", "r5", "r4"])
    s.arrow([(x2 + 4, Y), (x2 + 22, Y)])
    node(x2 + 26, 116, "싱크", "배리어 N 대기", False)

    def bracket(x0, x1_, label, color):
        yb = Y - 46
        s.add(f'<path d="M{x0},{yb + 8} L{x0},{yb} L{x1_},{yb} L{x1_},{yb + 8}" fill="none" '
              f'style="stroke:{V[color]}" stroke-width="1.8"/>')
        s.text((x0 + x1_) / 2, yb - 10, label, 12, color, 700, "middle")

    bracket(p1["r9"][0], p1["r7"][1], "N+1 몫", "sub")
    bracket(p2["r6"][0], p2["r6"][1], "N+1", "sub")
    bracket(p2["r5"][0], p2["r4"][1], "N 몫", "acc")
    rec_legend(s, ["barrier", "pre", "post", "state"])
    return s.render()


# ------------------------------------------------------------------ 배리어 정렬
def fig_alignment():
    s = Svg(0, 0, "배리어 정렬: 먼저 온 입력을 막고 늦은 입력을 기다린다")
    YA, YB = 60, 200
    box(s, 20, YA - 28, 120, 56, "소스 0", "입력 A", "panel", "acc")
    box(s, 20, YB - 28, 120, 56, "소스 1", "입력 B", "panel", "acc")
    op = box(s, 520, YA - 28, 150, YB - YA + 56, "합계 연산자", "", "panel", "acc", 1.6)
    channel(s, 146, 512, YA)
    channel(s, 146, 512, YB)
    # A: 배리어 N은 이미 연산자에 닿았고, 뒤 레코드는 막혀 있다
    s.rect(330, YA - 24, 176, 48, "warnbg", "warn", 1.4, 8, "5 3")
    rec(s, 342, YA, "a7", "post")
    rec(s, 386, YA, "a6", "post")
    barrier(s, 440, YA, "", 40)
    s.text(418, YA - 32, "막힘", 12, "warn", 700, "middle")
    s.badge(484, YA, "1")
    s.badge(316, YA, "4", "acc")
    # B: 배리어 앞 레코드가 아직 남아 있다
    barrier(s, 300, YB, "N", 40)
    rec(s, 380, YB, "b5", "pre")
    rec(s, 430, YB, "b4", "pre")
    s.badge(484, YB, "2", "acc")
    s.badge(320, YB + 34, "3", "ok")
    # 연산자 → 다음: 배리어 N 내보내기
    s.arrow([(672, (YA + YB) / 2), (740, (YA + YB) / 2)], "ok")
    s.text(706, (YA + YB) / 2 - 12, "배리어 N", 12, "ok", 700, "middle")
    rec_legend(s, ["barrier", "pre", "post"])
    return s.render()


# ------------------------------------------------------------------ 상태 올리기와 완료
def fig_snapshot():
    s = Svg(0, 0, "동기 사본과 비동기 업로드, 보고와 완료")
    L1, L2 = 70, 150
    s.text(20, L1 + 5, "처리", 13, "ink", 700)
    s.text(20, L2 + 5, "업로드", 13, "ink", 700)
    s.add(f'<line x1="90" y1="{L1}" x2="740" y2="{L1}" style="stroke:{V["line"]}" stroke-width="2"/>')
    s.add(f'<line x1="90" y1="{L2}" x2="740" y2="{L2}" style="stroke:{V["line"]}" stroke-width="2"/>')
    s.rect(90, L1 - 16, 170, 32, "accbg", "acc", 1.4, 6); s.text(175, L1 + 5, "레코드 처리", 12.5, "ink", 700, "middle")
    s.rect(268, L1 - 16, 64, 32, "warnbg", "warn", 1.8, 6); s.text(300, L1 + 5, "사본", 12.5, "warn", 700, "middle")
    s.rect(340, L1 - 16, 400, 32, "accbg", "acc", 1.4, 6); s.text(540, L1 + 5, "레코드 처리 계속", 12.5, "ink", 700, "middle")
    s.rect(262, L1 - 40, 8, 80, "warn", "warn", 1, 2)
    s.text(266, L1 - 46, "배리어 N 도착", 12, "warn", 700, "middle")
    s.rect(340, L2 - 16, 260, 32, "okbg", "ok", 1.6, 6); s.text(470, L2 + 5, "사본을 S3에 업로드", 12.5, "ok", 700, "middle")
    s.arrow([(300, L1 + 18), (300, L2), (336, L2)], "ok")
    box(s, 580, L2 + 56, 160, 50, "JobManager", None, "warnbg", "warn")
    s.arrow([(602, L2 + 4), (640, L2 + 52)], "warn")
    s.text(632, L2 + 22, "완료 + 파일 위치", 12, "warn", 700)
    s.badge(300, L1 + 34, "1"); s.badge(470, L2 + 30, "2", "ok"); s.badge(606, L2 + 36, "3")
    s.badge(752, L2 + 81, "4")
    s.text(740, L1 - 26, "시간 →", 12, "sub", 600, "end")
    return s.render()


# ------------------------------------------------------------------ 안에 든 것
def fig_contents():
    s = Svg(0, 0, "체크포인트 N 폴더에 든 것")
    box(s, 20, 30, 200, 60, "JobManager", None, "warnbg", "warn")
    for i, t in enumerate(("소스 서브태스크", "연산자 서브태스크", "싱크 서브태스크")):
        box(s, 20, 130 + i * 76, 200, 56, t, None, "panel", "acc")
    s.rect(380, 20, 300, 290, "soft", "sub", 1.4, 12)
    s.text(398, 48, "S3 · chk-N/", 14, "ink", 700)
    files = [("_metadata  (목차)", "warn"), ("소스 상태: 읽은 위치", "acc"),
             ("연산자 상태: 키별 값 · 타이머", "acc"), ("싱크 상태: 미커밋 트랜잭션 목록", "acc")]
    for i, (t, c) in enumerate(files):
        y = 66 + i * 58
        s.rect(398, y, 264, 42, "panel", c, 1.4, 6)
        s.text(414, y + 26, t, 12.5, "ink", 600)
    s.arrow([(222, 60), (396, 87)], "warn")
    for i in range(3):
        s.arrow([(222, 158 + i * 76), (396, 145 + i * 58)], "ok")
    s.text(300, 52, "목차 쓰기", 12, "warn", 700, "middle")
    return s.render()


# ------------------------------------------------------------------ TaskManager 장애
def fig_tm_failure():
    s = Svg(0, 0, "TaskManager 장애와 복구")
    jmb = [(40, 60, 170, 46), (250, 60, 170, 46)]
    s.zone(jmb, "JobManager (파드)", "warnbg")
    box(s, 40, 60, 170, 46, "JobMaster", None, "panel", "warn")
    box(s, 250, 60, 170, 46, "ResourceManager", None, "panel", "warn")
    box(s, 520, 60, 200, 46, "쿠버네티스", None, "soft", "line")
    # TM 줄
    box(s, 20, 200, 150, 56, "TaskManager 1", None, "tm", "acc")
    s.rect(200, 200, 150, 56, "badbg", "bad", 2.2, 8)
    s.text(275, 233, "TaskManager 2", 13, "bad", 700, "middle")
    s.add(f'<path d="M214,206 L336,250 M336,206 L214,250" style="stroke:{V["bad"]}" stroke-width="2.4" opacity="0.5"/>')
    box(s, 520, 200, 200, 56, "새 TaskManager", "새 파드", "tm", "ok", 1.8)
    # 저장소
    box(s, 20, 330, 330, 50, "S3 · 체크포인트 N", None, "soft", "sub")
    box(s, 520, 330, 200, 50, "Kafka (소스)", None, "soft", "sub")
    # ① 감지
    s.arrow([(260, 198), (180, 108)], "bad", dash=True); s.badge(238, 160, "1", "bad")
    # ② 취소
    s.arrow([(80, 108), (80, 196)], "warn"); s.badge(62, 152, "2")
    # ③ 새 파드
    s.arrow([(422, 83), (516, 83)], "warn"); s.badge(469, 66, "3")
    s.arrow([(620, 108), (620, 196)], "warn")
    # ④ 상태 복원
    s.arrow([(95, 328), (95, 260)], "ok")
    s.arrow([(352, 340), (516, 248)], "ok"); s.badge(434, 312, "4", "ok")
    s.text(110, 300, "복원", 12, "ok", 700)
    # ⑤ 위치부터 다시 읽기
    s.arrow([(620, 328), (620, 260)], "acc"); s.badge(640, 294, "5", "acc")
    s.text(658, 299, "위치 5부터 읽기", 12, "acc", 700)
    return s.render()


# ------------------------------------------------------------------ JobManager 장애
def fig_jm_failure():
    s = Svg(0, 0, "JobManager 장애와 HA")
    box(s, 20, 130, 160, 60, "쿠버네티스", "Deployment", "soft")
    s.rect(220, 20, 190, 60, "badbg", "bad", 2, 8)
    s.text(315, 56, "JobManager", 13, "bad", 700, "middle")
    s.add(f'<path d="M240,28 L390,72 M390,28 L240,72" style="stroke:{V["bad"]}" stroke-width="2.4" opacity="0.5"/>')
    box(s, 220, 130, 190, 60, "새 JobManager", None, "warnbg", "warn", 1.8)
    box(s, 500, 60, 240, 56, "HA ConfigMap", "리더 · 최신 체크포인트 포인터", "soft")
    box(s, 500, 164, 240, 56, "HA 저장소 (S3)", "잡 그래프 · 체크포인트 메타데이터", "soft")
    box(s, 150, 270, 150, 50, "TaskManager 1", None, "tm", "acc")
    box(s, 330, 270, 150, 50, "TaskManager 2", None, "tm", "acc")
    s.arrow([(182, 160), (216, 160)], "warn"); s.badge(199, 140, "1")
    s.arrow([(496, 96), (412, 148)], "warn"); s.badge(452, 108, "2")
    s.text(452, 160, "읽기", 12, "warn", 700, "middle")
    s.arrow([(496, 190), (412, 172)], "warn")
    s.arrow([(260, 266), (290, 194)], "ok"); s.arrow([(400, 266), (370, 194)], "ok"); s.badge(330, 232, "3", "ok")
    return s.render()


# ------------------------------------------------------------------ 체크포인트 시간 나눠 보기
def fig_duration():
    s = Svg(0, 0, "서브태스크 하나에서 본 체크포인트 시간")
    Y = 90
    s.add(f'<line x1="40" y1="{Y}" x2="660" y2="{Y}" style="stroke:{V["line"]}" stroke-width="2"/>')
    segs = [(40, 200, "Start Delay", "soft", "sub"), (200, 330, "Alignment", "warnbg", "warn"),
            (330, 400, "Sync", "warnbg", "warn"), (400, 624, "Async", "okbg", "ok")]
    for x0, x1, t, f, c in segs:
        s.rect(x0, Y - 16, x1 - x0 - 4, 32, f, c, 1.4, 6)
        s.text((x0 + x1 - 4) / 2, Y + 5, t, 12.5, "ink", 700, "middle")
    marks = [(40, "트리거"), (200, "첫 배리어"), (330, "마지막 배리어"), (620, "보고")]
    for x, t in marks:
        s.add(f'<line x1="{x}" y1="{Y + 20}" x2="{x}" y2="{Y + 30}" style="stroke:{V["sub"]}" stroke-width="1.6"/>')
        s.text(x, Y + 46, t, 12, "sub", 600, "middle")
    s.add(f'<path d="M40,{Y - 30} L40,{Y - 38} L620,{Y - 38} L620,{Y - 30}" fill="none" style="stroke:{V["acc"]}" stroke-width="1.8"/>')
    s.text(330, Y - 48, "이 서브태스크의 체크포인트 시간", 12, "acc", 700, "middle")
    s.text(668, Y + 5, "시간 →", 12, "sub", 600)
    return s.render()


# ------------------------------------------------------------------ 비정렬 체크포인트
def fig_unaligned():
    s = Svg(0, 0, "비정렬 체크포인트: 배리어가 버퍼 속 레코드를 앞지른다")

    def row(y, title, seq, state, out_barrier):
        s.text(20, y - 44, title, 13, "ink", 700)
        channel(s, 40, 350, y)
        x = 52
        for it in seq:
            if it == "|":
                barrier(s, x, y, "N", 40)
                x += 14
                continue
            kind, lab = it.split(":")
            rec(s, x, y, lab, kind)
            x += 44
        s.arrow([(354, y), (382, y)])
        s.rect(386, y - 28, 130, 56, "panel", "acc", 1.6, 8)
        s.text(451, y - 4, "합계 연산자", 13, "ink", 700, "middle")
        s.text(451, y + 16, state, 12, "ok" if out_barrier else "sub", 700, "middle")
        s.arrow([(518, y), (546, y)])
        channel(s, 552, 740, y)
        if out_barrier:
            barrier(s, 720, y, "", 40)

    row(70, "배리어 N이 입력 버퍼에 들어온 순간", ["post:r7", "post:r6", "|", "pre:r5", "pre:r4"], "합계 3", False)
    row(200, "비정렬로 처리한 직후", ["post:r7", "post:r6", "saved:r5", "saved:r4"], "합계 3 저장", True)
    s.text(150, 244, "r4 · r5도 체크포인트 N에 저장", 12, "ok", 700, "middle")
    s.text(740, 156, "배리어 N: 출력 버퍼 맨 앞", 12, "warn", 700, "end")
    rec_legend(s, ["barrier", "pre", "post", "saved"])
    return s.render()


FIGS = {
    "v2-checkpoint-barrier-stream": fig_barrier_stream,
    "v2-checkpoint-alignment": fig_alignment,
    "v2-checkpoint-snapshot": fig_snapshot,
    "v2-checkpoint-contents": fig_contents,
    "v2-checkpoint-tm-failure": fig_tm_failure,
    "v2-checkpoint-jm-failure": fig_jm_failure,
    "v2-checkpoint-duration": fig_duration,
    "v2-checkpoint-unaligned": fig_unaligned,
}
