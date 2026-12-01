"""v2-memory/memory-config 그림. TaskManager 메모리 여덟 칸과 계산 순서 배지."""
from svgkit import V, Svg  # noqa: F401


def bracket(s, x0, x1, y, label, up=True, color="sub"):
    """x0~x1 구간을 묶는 꺾쇠. up=True 면 막대 위, False 면 아래."""
    t = 8 if up else -8
    s.add(f'<path d="M{x0},{y + t} L{x0},{y} L{x1},{y} L{x1},{y + t}" fill="none" '
          f'style="stroke:{V[color]}" stroke-width="1.4"/>')
    s.text((x0 + x1) / 2, y - 8 if up else y + 18, label, 12.5, color, 700, "middle")


TM_SEGS = [  # (이름 줄들, 폭, 채움, 테두리)
    (("JVM", "Overhead"), 80, "soft", "sub"),
    (("JVM", "Metaspace"), 80, "soft", "sub"),
    (("Managed", "Memory"), 80, "accbg", "acc"),
    (("Network", "Memory"), 80, "accbg", "acc"),
    (("Framework", "Off-heap"), 80, "accbg", "acc"),
    (("Task", "Off-heap"), 80, "accbg", "acc"),
    (("Framework", "Heap"), 80, "okbg", "ok"),
    (("Task Heap",), 80, "okbg", "ok"),
]


def bar(s, segs, x=20, y=92, h=64, gap=8):
    xs = []
    for names, w, fill, st in segs:
        s.rect(x, y, w, h, fill, st, 1.5, 6)
        cy = y + h / 2 + 4.5 - (len(names) - 1) * 8.5
        for i, n in enumerate(names):
            s.text(x + w / 2, cy + i * 17, n, 12.5, "ink", 700, "middle")
        xs.append((x, x + w))
        x += w + gap
    return xs


def fig_order():
    """① JVM 몫 두 칸 ② Total Flink Memory 안의 비율 · 고정 다섯 칸 ③ 나머지 Task Heap."""
    s = Svg(0, 0, "TaskManager 메모리 계산 순서")
    y, h = 92, 64
    xs = bar(s, TM_SEGS, y=y, h=h)
    bracket(s, xs[0][0], xs[-1][1], 36, "Total Process Memory (taskmanager.memory.process.size)")
    bracket(s, xs[2][0], xs[-1][1], 74, "Total Flink Memory (taskmanager.memory.flink.size)", color="ink")
    yg = y + h + 14
    for (a, b, n) in ((0, 1, "1"), (2, 6, "2"), (7, 7, "3")):
        bracket(s, xs[a][0], xs[b][1], yg, "", up=False, color="warn")
        s.badge((xs[a][0] + xs[b][1]) / 2, yg + 20, n, "warn")
    yb = yg + 46
    bracket(s, xs[2][0], xs[5][1], yb, "Total Flink Memory 중 Off-heap", up=False, color="acc")
    bracket(s, xs[6][0], xs[7][1], yb, "JVM Heap", up=False, color="ok")
    return s.render()


FIGS = {"v2-memory-order": fig_order}
