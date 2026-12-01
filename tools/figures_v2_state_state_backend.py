"""v2-state/state-backend 그림. 여백·캔버스 크기는 svgkit 규칙을 따른다."""
from svgkit import V, Svg, chip, esc  # noqa: F401


def _mono(s, x, y, txt):
    s.add(f'<text x="{x}" y="{y}" font-size="13" style="fill:{V["ink"]};font-family:ui-monospace,Menlo,monospace" '
          f'font-weight="600">{esc(txt)}</text>')


# ------------------------------------------------------------- 현재 키로 읽고 쓰기: ① 현재 키 ② 꺼내기 ③ 넣기
def fig_access():
    s = Svg(0, 0, "현재 키로 상태 읽고 쓰기")
    # 들어오는 레코드 (오른쪽 것이 지금 처리하는 레코드)
    s.text(420, 24, "들어오는 레코드", 12.5, "sub", 700)
    for i, (k, on) in enumerate((("상품 B", False), ("상품 C", False), ("상품 A", True))):
        chip(s, 540 + i * 66, 8, 58, k, "warnbg" if on else "accbg", "warn" if on else "acc", "ink", 28, 12)
    # 연산자 코드
    s.rect(20, 128, 290, 128, "soft", "line", 1.4, 10)
    s.text(36, 152, "연산자 코드", 13.5, "ink", 700)
    s.rect(36, 164, 258, 34, "panel", "ok", 1.4, 6)
    _mono(s, 48, 186, "c = count.value()")
    s.rect(36, 208, 258, 34, "panel", "warn", 1.4, 6)
    _mono(s, 48, 230, "count.update(c + 1)")
    # 상태 백엔드
    s.rect(400, 76, 340, 270, "soft", "line", 1.4, 10)
    s.text(416, 100, "상태 백엔드", 13.5, "ink", 700)
    s.rect(416, 112, 308, 34, "warnbg", "warn", 1.6, 8)
    s.text(432, 134, "현재 키 = 상품 A", 13, "ink", 700)
    s.text(432, 176, "키", 12, "sub", 700)
    s.text(708, 176, "count", 12, "sub", 700, "end")
    for i, (k, v, on) in enumerate((("상품 A", "2 → 3", True), ("상품 B", "5", False), ("상품 C", "1", False))):
        y = 186 + i * 44
        s.rect(416, y, 308, 34, "okbg" if on else "panel", "ok" if on else "line", 1.6 if on else 1.2, 6)
        s.text(432, y + 22, k, 13, "ink", 600)
        s.text(708, y + 22, v, 13, "ok" if on else "ink", 700, "end")
    # ① 레코드 키 → 현재 키
    s.arrow([(701, 38), (701, 110)], "warn"); s.badge(678, 58, "1")
    # ② 꺼내기: 백엔드 칸 → 코드
    s.arrow([(414, 196), (352, 196), (352, 181), (296, 181)], "ok"); s.badge(352, 160, "2", "ok")
    s.text(368, 186, "읽기", 12, "ok", 700)
    # ③ 넣기: 코드 → 백엔드 칸
    s.arrow([(296, 225), (372, 225), (372, 212), (412, 212)], "warn"); s.badge(334, 246, "3")
    s.text(380, 240, "쓰기", 12, "warn", 700)
    return s.render()


# ------------------------------------------------------------- 서브태스크마다 따로인 상태 백엔드
def fig_per_subtask():
    s = Svg(0, 0, "서브태스크마다 따로인 상태 백엔드")
    s.rect(20, 20, 720, 296, "tm", "sub", 1.6, 14)
    s.text(38, 46, "TaskManager (파드 하나 · JVM 하나)", 14, "ink", 700)
    for i, x in enumerate((40, 390)):
        s.rect(x, 62, 330, 190, "panel", "sub", 1.2, 10, "6 4")
        s.text(x + 14, 84, f"슬롯 {i}", 12.5, "sub", 700)
        chip(s, x + 16, 96, 298, f"연산자 서브태스크 {i}", "okbg", "ok", "ink", 44, 13)
        s.arrow([(x + 165, 142), (x + 165, 166)], "ok")
        s.rect(x + 16, 168, 298, 70, "accbg", "acc", 1.8, 8)
        s.text(x + 165, 196, f"상태 백엔드 #{i}", 13.5, "ink", 700, "middle")
        s.text(x + 165, 220, "키 그룹 0 ~ 63" if i == 0 else "키 그룹 64 ~ 127", 12.5, "acc", 700, "middle")
    s.add(f'<line x1="372" y1="203" x2="388" y2="203" style="stroke:{V["bad"]}" stroke-width="2.4"/>')
    s.text(380, 194, "✕", 13, "bad", 700, "middle")
    chip(s, 40, 266, 680, "같이 쓰는 자원: JVM 힙 · 로컬 디스크", "warnbg", "warn", "warn", 36, 12.5)
    return s.render()


# ------------------------------------------------------------- 체크포인트: ① 올리기 · ② 복원
def fig_checkpoint():
    """왼쪽 HashMap, 오른쪽 RocksDB. 위 TM 안 저장 위치, 아래 체크포인트 저장소."""
    s = Svg(0, 0, "백엔드와 체크포인트 저장소")
    cols = (
        (20, "HashMap", "JVM Heap (TaskManager)",
         [("상품 A = 3", "okbg", "ok"), ("상품 B = 5", "okbg", "ok"), ("상품 C = 1", "okbg", "ok")],
         [("체크포인트 N · 전체", 150), ("N+1 · 전체", 150)], "직렬화해 전체", "힙으로 읽기"),
        (400, "RocksDB", "RocksDB 인스턴스 (TaskManager)",
         [("SST 1", "panel", "line"), ("SST 2", "panel", "line"), ("SST 3", "panel", "line")],
         [("SST 1", 90), ("SST 2", 90), ("SST 3", 90)], "SST 올리기", "내려받아 다시 엶"),
    )
    for x0, name, local, items, s3items, up, down in cols:
        s.text(x0, 36, name, 15, "ink", 700)
        s.rect(x0, 52, 340, 112, "tm", "sub", 1.4, 12)
        s.text(x0 + 16, 76, local, 12.5, "sub", 700)
        w = (308 - 10 * (len(items) - 1)) / len(items)
        for i, (lab, fill, st) in enumerate(items):
            chip(s, x0 + 16 + i * (w + 10), 94, w, lab, fill, st, "ink", 40, 12.5)
        s.rect(x0, 264, 340, 112, "soft", "line", 1.4, 12)
        s.text(x0 + 16, 288, "체크포인트 저장소 (예: S3)", 12.5, "sub", 700)
        xx = x0 + 16
        for lab, w2 in s3items:
            chip(s, xx, 306, w2, lab, "panel", "ok", "ink", 40, 12.5)
            xx += w2 + 10
        s.arrow([(x0 + 60, 168), (x0 + 60, 258)], "ok")
        s.badge(x0 + 38, 213, "1", "ok")
        s.text(x0 + 74, 218, up, 12.5, "ok", 700)
        s.arrow([(x0 + 210, 258), (x0 + 210, 168)], "acc")
        s.badge(x0 + 188, 213, "2", "acc")
        s.text(x0 + 224, 218, down, 12.5, "acc", 700)
    return s.render()


FIGS = {
    "v2-state-access": fig_access,
    "v2-state-per-subtask": fig_per_subtask,
    "v2-state-checkpoint": fig_checkpoint,
}
