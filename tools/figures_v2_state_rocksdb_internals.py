"""v2-state/rocksdb-internals 그림. 여백·캔버스 크기는 svgkit 규칙을 따른다."""
from svgkit import V, Svg, chip  # noqa: F401


# ------------------------------------------------------------- Flink 안의 RocksDB
def fig_rocksdb_layout():
    """TM 로컬 디스크 ⊃ 인스턴스(서브태스크마다) ⊃ 칼럼 패밀리(상태 이름마다) ⊃ 정렬된 키-값."""
    s = Svg(0, 0, "Flink 안의 RocksDB")
    s.rect(20, 20, 720, 368, "tm", "sub", 1.4, 14)
    s.text(36, 44, "TaskManager", 13, "ink", 700)
    # 인스턴스 0
    s.rect(36, 60, 500, 312, "panel", "sub", 1.2, 10, "6 4")
    s.text(52, 88, "RocksDB 인스턴스 · 서브태스크 0", 12.5, "sub", 700)
    s.badge(270, 83, "1")
    chip(s, 420, 70, 100, "WAL 끔", "badbg", "bad", "bad", 28, 12, dash="4 3")
    s.badge(404, 84, "5")
    # 칼럼 패밀리 count
    s.rect(52, 108, 468, 200, "accbg", "acc", 1.5, 8)
    s.text(68, 132, "칼럼 패밀리 · count", 12.5, "ink", 700)
    s.badge(200, 127, "2", "acc")
    s.text(68, 160, "키 = [키 그룹][키][namespace]", 12, "sub", 700)
    s.badge(276, 156, "3", "acc")
    s.text(408, 160, "값", 12, "sub", 700)
    s.badge(434, 156, "4", "acc")
    rows = (("KG 3", "상품 A", "10:00 윈도우", "3"), ("KG 3", "상품 C", "10:00 윈도우", "1"),
            ("KG 7", "상품 B", "10:00 윈도우", "5"))
    for i, (kg, k, ns, v) in enumerate(rows):
        y = 176 + i * 36
        chip(s, 68, y, 56, kg, "warnbg", "warn", "ink", 28, 12)
        chip(s, 132, y, 72, k, "panel", "line", "ink", 28, 12)
        chip(s, 212, y, 104, ns, "panel", "line", "ink", 28, 12, 600)
        s.arrow([(322, y + 14), (402, y + 14)], "sub", sw=1.4)
        chip(s, 408, y, 96, v, "panel", "line", "ink", 28, 12)
    s.text(68, 292, "KG = 키 그룹 (번호는 예시)", 12, "sub", 600)
    # 칼럼 패밀리 lastSeen (접힘)
    s.rect(52, 320, 468, 36, "accbg", "acc", 1.3, 8)
    s.text(68, 343, "칼럼 패밀리 · lastSeen", 12.5, "ink", 700)
    s.text(504, 343, "…", 13, "sub", 700, "end")
    # 인스턴스 1
    s.rect(552, 60, 172, 312, "panel", "sub", 1.2, 10, "6 4")
    s.text(566, 88, "인스턴스 · 서브태스크 1", 12.5, "sub", 700)
    s.text(566, 112, "키 그룹 64 ~ 127", 12, "sub", 600)
    for j, name in enumerate(("count", "lastSeen")):
        s.rect(564, 130 + j * 50, 148, 38, "accbg", "acc", 1.3, 8)
        s.text(578, 154 + j * 50, f"칼럼 패밀리 · {name}", 12, "ink", 700)
    return s.render()


# ------------------------------------------------------------- LSM 쓰기 경로
def fig_lsm_write():
    s = Svg(0, 0, "RocksDB 쓰기 경로")
    mem = [(190, 98, 170, 88), (390, 98, 170, 88)]
    s.zone(mem, "메모리", "accbg")
    chip(s, 20, 120, 120, "update()", "panel", "warn", "ink", 44, 13.5)
    s.rect(190, 98, 170, 88, "panel", "acc", 1.6, 8)
    s.text(275, 126, "memtable", 13.5, "ink", 700, "middle")
    s.text(275, 150, "A=3  B=5", 12, "sub", 600, "middle")
    s.text(275, 170, "(키 순 정렬)", 12, "sub", 400, "middle")
    s.rect(390, 98, 170, 88, "panel", "acc", 1.4, 8, "5 4")
    s.text(475, 126, "읽기 전용 memtable", 13, "ink", 700, "middle")
    s.text(475, 152, "가득 찬 것", 12, "sub", 600, "middle")
    # 디스크
    disk = [(190, 280, 550, 44), (190, 352, 550, 44), (190, 424, 550, 44)]
    s.zone(disk, "TM 로컬 디스크", "okbg")
    for lv, y in ((0, 280), (1, 352), (2, 424)):
        chip(s, 190, y, 50, f"L{lv}", "soft", "sub", "sub", 44, 13)
    for i, rng in enumerate(("a ~ z", "c ~ x", "b ~ y")):
        chip(s, 252 + i * 112, 280, 100, f"SST · {rng}", "panel", "ok", "ink", 44, 12, 600)
    for i, rng in enumerate(("a ~ h", "i ~ p", "q ~ z")):
        chip(s, 252 + i * 164, 352, 156, f"SST · {rng}", "panel", "ok", "ink", 44, 12, 600)
    for i, rng in enumerate(("a ~ e", "f ~ k", "l ~ r", "s ~ z")):
        chip(s, 252 + i * 122, 424, 114, f"SST · {rng}", "panel", "ok", "ink", 44, 12, 600)
    s.arrow([(142, 142), (188, 142)], "warn"); s.badge(165, 120, "1")
    s.arrow([(362, 142), (388, 142)], "acc"); s.badge(375, 120, "2", "acc")
    s.arrow([(475, 188), (475, 222), (414, 222), (414, 276)], "ok"); s.badge(444, 222, "3", "ok")
    s.arrow([(700, 326), (700, 350)], "sub"); s.badge(724, 338, "4", "sub")
    s.arrow([(700, 398), (700, 422)], "sub")
    return s.render()


# ------------------------------------------------------------- 읽기 경로
def fig_read_path():
    s = Svg(0, 0, "RocksDB 읽기 경로")
    chip(s, 20, 20, 150, "value() · 키 A", "panel", "warn", "ink", 40, 13)
    rows = [
        ("memtable", 80, [("없음", False)]),
        ("읽기 전용 memtable", 140, [("없음", False)]),
        ("L0 (최신부터, 찾을 때까지)", 200, [("SST 3 · 없음", False), ("SST 2 · 없음", False), ("SST 1 · 없음", False)]),
        ("L1 (범위 맞는 1개)", 270, [("a ~ h", True), ("i ~ p", False), ("q ~ z", False)]),
        ("L2 (안 봄)", 340, [("a ~ e", False), ("f ~ k", False), ("l ~ r", False), ("s ~ z", False)]),
    ]
    for name, y, files in rows:
        s.text(44, y + 26, name, 12.5, "ink", 700)
        w = 288 / len(files) - 8
        for i, (lab, on) in enumerate(files):
            x = 194 + i * (w + 8)
            l2 = name.startswith("L2")
            fill, st = ("okbg", "ok") if on else (("soft", "line") if l2 else ("panel", "line"))
            chip(s, x, y + 6, w, lab, fill, st, "ok" if on else ("sub" if l2 else "ink"), 32, 12, 600)
    s.add(f'<line x1="28" y1="84" x2="28" y2="300" style="stroke:{V["warn"]}" stroke-width="2"/>')
    s.arrow([(95, 62), (95, 82)], "warn")
    for y in (118, 178, 248):
        s.arrow([(28, y), (28, y + 22)], "warn")
    s.badge(180, 104, "1"); s.badge(180, 228, "2"); s.badge(180, 298, "3")
    # SST 파일 하나 안
    bx, by = 520, 120
    s.rect(bx, by + 60, 156, 202, "soft", "sub", 1.4, 12, "6 4")
    s.text(bx + 16, by + 86, "SST 파일 하나 안", 13.5, "ink", 700)
    s.badge(bx + 134, by + 104, "4")
    chip(s, bx + 16, by + 114, 120, "인덱스 블록", "panel", "acc", "ink", 40, 13)
    chip(s, bx + 16, by + 184, 120, "데이터 블록", "panel", "ok", "ink", 40, 13)
    s.arrow([(bx + 76, by + 156), (bx + 76, by + 182)], "acc")
    chip(s, bx + 166, by + 184, 76, "블록 캐시", "warnbg", "warn", "ink", 40, 12)
    s.text(bx + 204, by + 244, "메모리", 12, "warn", 600, "middle")
    s.arrow([(bx + 164, by + 204), (bx + 138, by + 204)], "warn", dash=True)
    s.add(f'<path d="M482,292 C500,292 500,260 {bx - 2},260" fill="none" style="stroke:{V["ok"]}" '
          f'stroke-width="1.6" stroke-dasharray="5 4"/>')
    return s.render()


# ------------------------------------------------------------- RocksDB 메모리가 잡히는 곳
def fig_rocksdb_memory():
    s = Svg(0, 0, "RocksDB 메모리가 잡히는 곳")
    s.rect(20, 20, 720, 300, "panel", "warn", 1.6, 14, "8 5")
    s.text(38, 46, "파드 메모리 한도", 13.5, "warn", 700)
    s.badge(170, 41, "4")
    s.rect(36, 62, 688, 240, "tm", "sub", 1.4, 12)
    s.text(52, 88, "TM 프로세스 (Total Process Memory)", 13.5, "ink", 700)
    # JVM Heap
    s.rect(52, 104, 104, 182, "okbg", "ok", 1.5, 8)
    s.text(104, 190, "JVM Heap", 13, "ink", 700, "middle")
    s.text(104, 210, "연산자 객체", 12, "sub", 600, "middle")
    # Managed Memory
    s.rect(168, 104, 384, 182, "accbg", "acc", 1.6, 8)
    s.text(182, 128, "Managed Memory (native)", 13, "ink", 700)
    s.badge(370, 123, "1", "acc")
    for i, x in enumerate((180, 368)):
        s.rect(x, 142, 172, 132, "panel", "sub", 1.2, 8, "6 4")
        s.text(x + 12, 164, f"슬롯 {i} 몫", 12.5, "sub", 700)
        for j, name in enumerate(("memtable", "블록 캐시")):
            chip(s, x + 12, 176 + j * 46, 148, name, "panel", "acc", "ink", 36, 12.5)
    s.badge(268, 159, "2", "acc")
    # JVM Overhead
    s.rect(564, 104, 148, 182, "soft", "sub", 1.4, 8)
    s.text(576, 128, "JVM Overhead", 13, "ink", 700)
    for j, name in enumerate(("싱크 쓰기 버퍼", "lookup 캐시")):
        chip(s, 576, 142 + j * 46, 124, name, "panel", "warn", "ink", 36, 12, 600, dash="5 4")
    s.text(638, 256, "계산 밖 native", 12, "warn", 700, "middle")
    s.badge(638, 274, "3")
    # 넘치면
    s.arrow([(640, 322), (640, 352)], "bad")
    s.text(654, 350, "OOMKilled", 13.5, "bad", 700)
    return s.render()


# ------------------------------------------------------------- 증분 체크포인트
def fig_incremental():
    """왼쪽부터 시간 순: ① 체크포인트 N → ② 컴팩션 → ③ 체크포인트 N+1, 아래 저장소에서 ④ 정리."""
    s = Svg(0, 0, "증분 체크포인트")
    for n, x, title, files in ((1, 20, "체크포인트 N 시점 · 로컬 SST", [("1", 0), ("2", 0), ("3", 0)]),
                               (3, 400, "체크포인트 N+1 시점 · 로컬 SST", [("3", 0), ("4", 1), ("5", 1)])):
        s.rect(x, 20, 340, 110, "soft", "line", 1.4, 12)
        s.badge(x + 26, 41, str(n), "acc" if n == 1 else "ok")
        s.text(x + 44, 46, title, 13, "ink", 700)
        for j, (k, new) in enumerate(files):
            chip(s, x + 20 + j * 104, 64, 92, f"SST {k}", "okbg" if new else "panel", "ok" if new else "line",
                 "ok" if new else "ink", 44, 13)
    s.badge(380, 52, "2", "sub")
    s.arrow([(364, 86), (396, 86)], "sub")
    # 저장소
    s.rect(20, 200, 720, 158, "soft", "line", 1.4, 12)
    s.text(60, 226, "체크포인트 저장소 · shared/", 13, "ink", 700)
    xs = {str(n): 50 + (n - 1) * 140 for n in range(1, 6)}
    for n, x in xs.items():
        gone = n in ("1", "2")
        chip(s, x, 244, 110, f"SST {n}", "panel", "line" if gone else "ok", "sub" if gone else "ink", 40, 13,
             dash="5 4" if gone else None)
    s.add(f'<path d="M50,298 L50,306 L440,306 L440,298" fill="none" style="stroke:{V["acc"]}" stroke-width="2"/>')
    s.text(245, 324, "체크포인트 N이 참조", 12, "acc", 700, "middle")
    s.add(f'<path d="M330,312 L330,320 L720,320 L720,312" fill="none" style="stroke:{V["ok"]}" stroke-width="2"/>')
    s.text(525, 340, "체크포인트 N+1이 참조", 12, "ok", 700, "middle")
    s.arrow([(190, 132), (190, 196)], "acc")
    s.arrow([(570, 132), (570, 196)], "ok")
    s.badge(36, 221, "4", "sub")
    return s.render()


FIGS = {
    "v2-state-rocksdb-layout": fig_rocksdb_layout,
    "v2-state-lsm-write": fig_lsm_write,
    "v2-state-read-path": fig_read_path,
    "v2-state-rocksdb-memory": fig_rocksdb_memory,
    "v2-state-incremental": fig_incremental,
}
