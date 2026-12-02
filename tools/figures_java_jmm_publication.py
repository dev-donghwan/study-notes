"""java/publication 그림. 예시는 Box(a, b = 42) 와 공유 변수 box. 여백은 svgkit 규칙."""
from svgkit import V, Svg, chip, legend  # noqa: F401
from figures_java_jmm_happens_before import T1, T2, node


# ------------------------------------------------------------- (1) final 필드: freeze 뒤 공개
def fig_freeze():
    s = Svg(0, 0, "freeze 뒤 공개된 참조로 읽은 final 필드")
    X1, X2, W = 40, 420, 220
    s.zone([(X1, 70, W, 30), (X1, 130, W, 30)], "생성자", "panel", top=70)
    s.text(X1 + W / 2, 18, "T1", 13, "acc", 700, "middle")
    s.text(X2 + W / 2, 18, "T2", 13, "ok", 700, "middle")
    node(s, X1, 70, W, "a = 42 · b = 42", T1, "1")
    node(s, X1, 130, W, "freeze a", T1, "2")
    node(s, X1, 214, W, "box = 참조", T1, "3")
    node(s, X2, 214, W, "r = box (참조)", T2, "4")
    node(s, X2, 294, W, "r.a · r.b 읽기", T2, "5")
    chip(s, X2 - 60, 364, 150, "r.a = 42 보장", "okbg", "ok")
    chip(s, X2 + 110, 364, 170, "r.b = 0 또는 42", "warnbg", "warn")
    s.arrow([(X1 + W / 2, 102), (X1 + W / 2, 126)], "sub")
    s.arrow([(X1 + W / 2, 176), (X1 + W / 2, 210)], "sub")
    s.arrow([(X1 + W + 2, 229), (X2 - 4, 229)], "bad", dash=True)
    s.text((X1 + W + X2) / 2, 220, "동기화 없음", 12, "bad", 700, "middle")
    s.arrow([(X2 + W / 2, 246), (X2 + W / 2, 290)], "sub")
    s.arrow([(X2 + 40, 326), (X2 + 15, 360)], "ok")
    s.arrow([(X2 + 180, 326), (X2 + 195, 360)], "warn")
    return s.render()


# ------------------------------------------------------------- (2) 넘기는 방법 고르기
def fig_choose():
    s = Svg(0, 0, "객체를 넘기는 방법 고르기")
    q = chip(s, 230, 20, 260, "공개 뒤에 상태가 바뀌나", "panel", "line")
    s.badge(222, 20, "1", "acc")
    chip(s, 40, 120, 280, "불변 객체: 모든 필드 final", "okbg", "ok")
    s.badge(32, 120, "2", "ok")
    chip(s, 400, 120, 280, "안전한 공개로 참조를 넘김", "accbg", "acc")
    s.badge(392, 120, "3", "acc")
    chip(s, 400, 210, 280, "공개 뒤의 쓰기마다 hb", "accbg", "acc")
    s.badge(392, 210, "4", "acc")
    chip(s, 40, 210, 280, "어떤 경로로 넘겨도 필드가 보임", "panel", "ok", size=12)
    s.arrow([(300, 52), (180, 116)], "ok")
    s.text(222, 84, "아니오", 12, "ok", 700, "end")
    s.arrow([(420, 52), (540, 116)], "acc")
    s.text(498, 84, "예", 12, "acc", 700)
    s.arrow([(180, 152), (180, 206)], "ok")
    s.arrow([(540, 152), (540, 206)], "acc")
    return s.render()


FIGS = {
    "java-jmm-freeze": fig_freeze,
    "java-jmm-choose": fig_choose,
}
