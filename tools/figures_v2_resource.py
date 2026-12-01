"""v2-resource/resource 그림. 여백·캔버스 크기는 svgkit 규칙을 따른다."""
from svgkit import V, Svg, chip, legend  # noqa: F401


def bracket(s, x0, x1, y, label, up=True, color="sub", dy=0):
    """x0~x1 구간을 묶는 꺾쇠. up=True 면 막대 위, False 면 아래. dy 로 라벨만 더 내린다."""
    t = 8 if up else -8
    s.add(f'<path d="M{x0},{y + t} L{x0},{y} L{x1},{y} L{x1},{y + t}" fill="none" '
          f'style="stroke:{V[color]}" stroke-width="1.4"/>')
    s.text((x0 + x1) / 2, (y - 8 if up else y + 18) + dy, label, 12.5, color, 700, "middle")


# ------------------------------------------------------------- 공통: TM 메모리 막대 (Flink 2.2 상세 메모리 모델의 8칸)
TM_SEGS = [  # (이름 줄들, 폭, 채움, 테두리)
    (("JVM", "Overhead"), 76, "soft", "sub"),
    (("JVM", "Metaspace"), 76, "soft", "sub"),
    (("Managed", "Memory"), 92, "accbg", "acc"),
    (("Network", "Memory"), 76, "accbg", "acc"),
    (("Framework", "Off-heap"), 76, "accbg", "acc"),
    (("Task", "Off-heap"), 76, "accbg", "acc"),
    (("Framework", "Heap"), 76, "okbg", "ok"),
    (("Task", "Heap"), 92, "okbg", "ok"),
]


def bar(s, segs, x=20, y=92, h=64, gap=8):
    """칸을 왼쪽부터 나란히 그리고 각 칸의 (x0, x1)을 돌려준다."""
    xs = []
    for names, w, fill, st in segs:
        s.rect(x, y, w, h, fill, st, 1.5, 6)
        cy = y + h / 2 + 4.5 - (len(names) - 1) * 8.5
        for i, n in enumerate(names):
            s.text(x + w / 2, cy + i * 17, n, 12.5, "ink", 700, "middle")
        xs.append((x, x + w))
        x += w + gap
    return xs


# ------------------------------------------------------------- 1장: TM 메모리 구성
def fig_layout():
    s = Svg(0, 0, "TaskManager 메모리 구성")
    y, h = 92, 64
    xs = bar(s, TM_SEGS, y=y, h=h)
    bracket(s, xs[0][0], xs[-1][1], 36, "Total Process Memory (taskmanager.memory.process.size)")
    bracket(s, xs[2][0], xs[-1][1], 74, "Total Flink Memory (taskmanager.memory.flink.size)", color="ink")
    yb = y + h + 18
    bracket(s, xs[0][0], xs[1][1], yb, "JVM 몫", up=False)
    bracket(s, xs[2][0], xs[5][1], yb, "Off-heap Memory", up=False, color="acc")
    bracket(s, xs[6][0], xs[7][1], yb, "JVM Heap", up=False, color="ok")
    return s.render()


# ------------------------------------------------------------- 3장: JVM이 거는 한도
def fig_limits():
    s = Svg(0, 0, "JVM이 거는 한도")
    y, h = 40, 64
    xs = bar(s, TM_SEGS, y=y, h=h)
    yb = y + h + 18
    bracket(s, xs[0][0], xs[0][1], yb, "한도 없음", up=False, color="bad")
    bracket(s, xs[1][0], xs[1][1], yb, "-XX:MaxMetaspaceSize", up=False, dy=22)
    bracket(s, xs[2][0], xs[2][1], yb, "한도 없음", up=False, color="bad")
    bracket(s, xs[3][0], xs[5][1], yb, "-XX:MaxDirectMemorySize", up=False, color="acc")
    bracket(s, xs[6][0], xs[7][1], yb, "-Xmx", up=False, color="ok")
    for k in (0, 2):
        s.text((xs[k][0] + xs[k][1]) / 2, y - 12, "native", 12.5, "bad", 700, "middle")
    s.text((xs[3][0] + xs[5][1]) / 2, y - 12, "direct", 12.5, "acc", 700, "middle")
    s.text((xs[6][0] + xs[7][1]) / 2, y - 12, "힙", 12.5, "ok", 700, "middle")
    s.text((xs[1][0] + xs[1][1]) / 2, y - 12, "metaspace", 12.5, "sub", 700, "middle")
    return s.render()


# ------------------------------------------------------------- 4장: 슬롯이 나누는 것
def fig_slots():
    s = Svg(0, 0, "슬롯 둘인 TaskManager")
    s.rect(20, 20, 700, 330, "tm", "sub", 1.6, 14)
    s.text(38, 46, "TaskManager (taskmanager.numberOfTaskSlots: 2)", 13.5, "ink", 700)
    for i, x in enumerate((40, 386)):
        s.rect(x, 62, 314, 206, "panel", "sub", 1.2, 10, "6 4")
        s.text(x + 14, 84, f"슬롯 {i}", 12.5, "sub", 700)
        for j, name in enumerate(("소스", "map", "집계")):
            bx = x + 16 + j * 98
            chip(s, bx, 98, 84, f"{name} [{i}]", "okbg", "ok", h=44, size=13)
        s.rect(x + 16, 166, 282, 84, "accbg", "acc", 1.6, 8)
        s.text(x + 157, 200, "Managed Memory 몫 ½", 13.5, "ink", 700, "middle")
        s.text(x + 157, 224, "이 슬롯의 서브태스크만 씀", 12.5, "acc", 700, "middle")
    s.rect(40, 286, 660, 48, "warnbg", "warn", 1.2, 8)
    s.text(370, 315, "슬롯끼리 같이 쓰는 것: CPU · Task Heap · Task Off-heap · Network Memory", 13, "warn", 700, "middle")
    return s.render()


# ------------------------------------------------------------- 5장: 슬롯 몫을 소비자끼리 나누기
def fig_weights():
    s = Svg(0, 0, "슬롯 몫을 소비자 종류끼리 나누기")
    rows = (
        ("RocksDB + Python UDF", [("STATE_BACKEND 70", 0.7, "accbg", "acc"), ("PYTHON 30", 0.3, "okbg", "ok")]),
        ("RocksDB만", [("STATE_BACKEND 전부", 1.0, "accbg", "acc")]),
        ("HashMap만 (소비자 없음)", [("쓰는 곳 없음", 1.0, "panel", "line")]),
    )
    s.text(240, 24, "슬롯 하나의 Managed Memory 몫", 12.5, "sub", 700)
    for k, (title, parts) in enumerate(rows):
        y = 40 + k * 56
        s.text(20, y + 26, title, 13, "ink", 700)
        bx, bw = 240, 480
        for i, (lab, frac, fill, st) in enumerate(parts):
            w = bw * frac - (8 if len(parts) > 1 and i < len(parts) - 1 else 0)
            s.rect(bx, y, w, 40, fill, st, 1.4, 6, "5 4" if st == "line" else None)
            s.text(bx + w / 2, y + 25, lab, 12.5, "ink" if st != "line" else "sub", 700, "middle")
            bx += w + 8
    return s.render()


# ------------------------------------------------------------- 6장: Network Memory의 풀
def fig_network():
    s = Svg(0, 0, "NetworkBufferPool과 LocalBufferPool")
    for k, (x, name, pool) in enumerate(((20, "map [0]", "LocalBufferPool (출력)"),
                                         (400, "집계 [2]", "LocalBufferPool (입력)"))):
        s.rect(x, 20, 340, 300, "tm", "sub", 1.6, 14)
        s.text(x + 18, 46, f"TaskManager {k + 1}", 13.5, "ink", 700)
        s.rect(x + 16, 62, 308, 84, "accbg", "acc", 1.6, 10)
        s.text(x + 30, 84, "NetworkBufferPool", 13, "ink", 700)
        for i in range(8):
            s.rect(x + 30 + i * 35, 98, 27, 32, "panel", "acc", 1.2, 4)
        s.rect(x + 16, 196, 308, 108, "panel", "sub", 1.2, 10, "6 4")
        s.text(x + 30, 218, name, 12.5, "sub", 700)
        s.rect(x + 30, 230, 280, 60, "okbg", "ok", 1.4, 8)
        s.text(x + 170, 250, pool, 12.5, "ink", 700, "middle")
        for i in range(3):
            s.rect(x + 122 + i * 34, 258, 26, 24, "panel", "acc", 1.2, 4)
        s.arrow([(x + 170, 150), (x + 170, 226)], "acc")
        s.text(x + 178, 180, "세그먼트를 받아 감", 12.5, "acc", 700)
    s.arrow([(334, 274), (424, 274)], "ok")
    s.text(380, 342, "칸 하나 = 세그먼트 (기본 32KB)", 12.5, "acc", 700, "middle")
    s.text(380, 264, "전송", 12.5, "ok", 700, "middle")
    return s.render()


# ------------------------------------------------------------- 7장: JM 메모리 구성
def fig_jm():
    s = Svg(0, 0, "JobManager 메모리 구성")
    segs = [(("JVM", "Overhead"), 100, "soft", "sub"), (("JVM", "Metaspace"), 100, "soft", "sub"),
            (("Off-heap", "Memory"), 140, "accbg", "acc"), (("JVM Heap",), 340, "okbg", "ok")]
    xs = bar(s, segs, y=92)
    bracket(s, xs[0][0], xs[-1][1], 36, "Total Process Memory (jobmanager.memory.process.size)")
    bracket(s, xs[2][0], xs[-1][1], 74, "Total Flink Memory (jobmanager.memory.flink.size)", color="ink")
    return s.render()


FIGS = {
    "v2-resource-layout": fig_layout,
    "v2-resource-limits": fig_limits,
    "v2-resource-slots": fig_slots,
    "v2-resource-weights": fig_weights,
    "v2-resource-network": fig_network,
    "v2-resource-jm": fig_jm,
}
