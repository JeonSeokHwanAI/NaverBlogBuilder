"""원데이클래스 안내 5장 (dream8431/224487993504 구도, 966x1208) — 헤드리스(창 없음), 5장 약 3초.
usage: python -X utf8 oneday_class_headless.py [1 2 3 4 5]   (번호 생략 = 전부)
소재: docs/10.input/images/20261124_원데이클래스/소재_01·02.jpg, 붓 글꼴 East Sea Dokdo(사용자 설치).
"""
import os, sys, json
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))))  # 프로젝트 루트 (어느 PC·OS 든)
PJ = lambda s: os.path.join(ROOT, *s.strip("\\").split("\\"))  # 루트 + 「\a\b」 → OS 에 맞는 경로
sys.path.insert(0, PJ(r"\.claude\skills\photocraft\scripts"))
from pcraft import Headless

IN = PJ(r"\docs\10.input\images\20261124_원데이클래스")
OUT = PJ(r"\docs\30.output\31.posts\images\20261124_원데이클래스")
W, H = 966, 1208
RED, DRED, INK = "#BB2828", "#5E0000", "#721D1D"
BRUSH, SANS = "East Sea Dokdo", "Noto Sans KR"
ONLY = set(sys.argv[1:])

app = Headless([IN], OUT)
_open = [False]


def new(bg):
    if _open[0]:
        app.close()
    app.new(W, H, background="white"); _open[0] = True
    app.shape("rect", [0, 0, W, H], fill=bg, name="배경")


def bounds(lid):
    for l in app.inspect()["layers"]:
        if l["id"] == lid:
            return l.get("bounds") or l.get("rect")


def footer(band=True):
    if band:
        app.shape("rect", [0, 1065, W, 143], fill="#FFFFFF", name="하단 띠")
    t = app.text(W / 2, 1127, "NaverBlog 스튜디오 인천 부평점™", 34, "#333333", font=SANS, weight=700, align="center", name="하단 지점명")
    n = len("NaverBlog 스튜디오 인천 부평점")
    app.ex("type.setStyle", {"layer": t, "range": [n, n + 1], "size": 16, "baselineShift": 14}, soft=True)
    app.text(W / 2, 1180, "NAVERBLOG STUDIO", 34, "#333333", font="Pretendard", weight=700, align="center", tracking=300, name="하단 영문")


def brush(x, y, s, size, color, align=None, stroke=None, name=None):
    t = app.text(x, y, s, size, color, font=BRUSH, align=align, name=name)
    stroke = stroke or (color, 3)   # 붓 글꼴이 원본보다 가늘어 같은 색 테두리로 굵게
    if stroke:
        app.select(t); app.ex("layer.layerStyle.stroke", {"size": stroke[1], "color": stroke[0], "position": "outside"})
    return t


def done(stem):
    app.save_all(stem, exts=("jpg", "psd"))   # 헤드리스 JPG 화질 90
    print("saved", stem)


# ---------- 1. 표지 (인물 + 큰 원)
if not ONLY or "1" in ONLY:
    new("#E7D9D9")
    app.shape("ellipse", [455, 270, 680, 660], fill="#DCC5C6", name="큰 원")
    t = brush(W / 2, 150, "12월 NaverBlog 원데이 클래스", 82, "#111111", align="center", name="제목")
    app.ex("type.setStyle", {"layer": t, "range": [0, 3], "color": RED, "size": 104})
    app.shape("line", [0, 0, 1, 1], fill="#7D7474", name="제목 밑줄", **{"from": [86, 185], "to": [884, 185], "weight": 3})
    for i, s in enumerate(["통증개선", "체형교정", "운동능력 향상"]):
        brush(762, 420 + i * 88, s, 92, RED, align="center", stroke=(DRED, 3), name=s)
    app.shape("roundedRect", [488, 700, 430, 60], fill="#F0E2E3", radius=14, name="날짜 알약")
    brush(703, 745, "12.9(수) 오전 10시30분", 50, "#111111", align="center", name="날짜")
    brush(700, 868, "홍길동 원장", 40, INK, align="center", name="원장")
    # 원본 1856x2304, 40% → 742x922. 몸 왼쪽 x≈450·머리 위 y≈260 → 캔버스 (10, 350)
    p = app.place(IN + "/소재_01.jpg", scale=40, center=[10 - 450 * .4 + 742 / 2, 350 - 260 * .4 + 921.6 / 2], name="강사")
    app.ex("layer.rasterize.smartObject", {"layer": p}, soft=True)
    app.ex("layer.removeBackground", {"layer": p})
    print("강사", bounds(p))
    footer()
    done("원데이_1_표지")

# ---------- 2. 소개 글
if not ONLY or "2" in ONLY:
    new("#FFF4F4")
    app.shape("ellipse", [-155, -145, 530, 530], fill="#EBD3D3", name="원 왼위")
    app.shape("ellipse", [770, 550, 520, 520], fill="#FAECEC", name="원 오른아래")
    app.text(48, 230, "2시간의 마법같은 시간!", 50, RED, font=SANS, weight=700, name="소제목")
    app.text(62, 307, "NaverBlog 원데이 클래스는", 38, "#222222", font=SANS, weight=400)
    app.text(62, 377, "볼 메소드를 처음 접하는 입문자를 위한", 38, "#222222", font=SANS, weight=700)
    app.text(62, 447, "120분 체험형 클래스 입니다.", 38, "#222222", font=SANS, weight=400)
    lines = [("어깨와 허리를 중심으로", [(0, 6)]),
             ("볼의 핵심 이론과 주요 동작을 배우며", []),
             ("통증이 줄고 몸의 움직임의 변화됨을", [(0, 18)]),
             ("즉각적으로 경험할수 있는 시간입니다.", [(0, 8)])]
    for i, (s, reds) in enumerate(lines):
        t = app.text(852, 757 + i * 60, s, 38, "#222222", font=SANS, weight=400, align="right", name=s[:8])
        for a, z in reds:
            app.ex("type.setStyle", {"layer": t, "range": [a, z], "color": RED, "font": SANS, "weight": 700})
    footer()
    done("원데이_2_소개")

# ---------- 3. 수업 사진
if not ONLY or "3" in ONLY:
    new("#FFF7F7")
    for i, s in enumerate(["NAVERBLOG", "ONE DAY CLASS"]):
        t = app.text(38, 165 + i * 108, s, 96, RED, font="Pretendard", weight=900, tracking=-30, name=s)
        app.select(t); app.ex("layer.layerStyle.stroke", {"size": 5, "color": DRED, "position": "outside"})
    t = app.text(38, 432, "통증의 원인에 대해서 배우고", 42, DRED, font=SANS, weight=700, name="부제1")
    app.ex("type.setStyle", {"layer": t, "range": [0, 6], "color": RED})
    app.text(38, 488, "근본적인 해결 방안도 제시하는 NaverBlog 원데이클래스", 31, DRED, font=SANS, weight=700, name="부제2")
    app.shape("line", [0, 0, 1, 1], fill=DRED, name="구분선", **{"from": [0, 543], "to": [W, 543], "weight": 3})
    sc = W / 1024                                  # 1024x572 → 966x540, 위 20px 잘림
    p = app.place(IN + "/소재_02.jpg", scale=sc * 100, center=[W / 2, 553 + 572 * sc / 2], name="수업 사진")
    print("사진", bounds(p))
    # 사진 영역 573~1080만 보이게
    app.ex("select.rect", {"x": 0, "y": 573, "width": W, "height": 507})
    app.ex("layer.layerMask.revealSelection", {"layer": p})
    app.ex("select.deselect", soft=True)
    t = app.text(W / 2, 1150, "NaverBlog 스튜디오 인천 부평점™", 30, "#333333", font=SANS, weight=700, align="center", name="하단 지점명")
    n = len("NaverBlog 스튜디오 인천 부평점")
    app.ex("type.setStyle", {"layer": t, "range": [n, n + 1], "size": 14, "baselineShift": 12}, soft=True)
    app.text(W / 2, 1192, "NAVERBLOG STUDIO", 28, "#333333", font="Pretendard", weight=700, align="center", tracking=300, name="하단 영문")
    done("원데이_3_수업")

# ---------- 4. 안내 표
if not ONLY or "4" in ONLY:
    new("#FFF4F4")
    brush(W / 2, 200, "NaverBlog 원데이 클래스 안내", 74, INK, align="center", name="표 제목")
    app.shape("line", [0, 0, 1, 1], fill=INK, name="제목 밑줄", **{"from": [0, 248], "to": [W, 248], "weight": 2})
    rows = [("교육일정", "12월 9일 (수) / 오전 10시 30분"), ("교육비", "6만원"), ("선등록혜택", "5만원 (11월30일까지)"),
            ("등록방법", "교육비 입금후 문자전송 필수"), ("입금계좌", "OO은행) 000-0000-0000-00 / 예금주)홍길동"),
            ("등록마감", "12월 5일 (토)"), ("교육장소", "NaverBlog 스튜디오 인천부평점\n인천 부평구 OO로 000, OO빌딩 501호"),
            ("교육문의", "010-0000-0000")]
    X0, X1, X2, Y0, RH = 46, 296, 918, 285, 89.5
    app.shape("rect", [X0, Y0, X1 - X0, RH * 8], fill="#EBD3D3", name="머리칸")
    app.shape("rect", [X1, Y0, X2 - X1, RH * 8], fill="#FFF4F4", name="내용칸")
    for i, (k, v) in enumerate(rows):
        y = Y0 + i * RH
        app.text((X0 + X1) / 2, y + 60, k, 38, INK, font=SANS, weight=400, align="center", name=k)
        if "\n" in v:
            a, b_ = v.split("\n")
            app.text(X1 + 16, y + 42, a, 30, INK, font=SANS, weight=400, name=k + " 내용")
            app.text(X1 + 16, y + 78, b_, 25, INK, font=SANS, weight=400, name=k + " 주소")
        else:
            app.text(X1 + 16, y + 57, v, 30, INK, font=SANS, weight=400, name=k + " 내용")
        if i:
            app.shape("line", [0, 0, 1, 1], fill="#222222", name="가로줄", **{"from": [X0, y], "to": [X2, y], "weight": 2})
    app.shape("line", [0, 0, 1, 1], fill="#222222", name="세로줄", **{"from": [X1, Y0], "to": [X1, Y0 + RH * 8], "weight": 2})
    YB = Y0 + RH * 8
    for a, z in [((X0, Y0), (X2, Y0)), ((X0, YB), (X2, YB)), ((X0, Y0), (X0, YB)), ((X2, Y0), (X2, YB))]:
        app.shape("line", [0, 0, 1, 1], fill="#222222", name="테두리", **{"from": list(a), "to": list(z), "weight": 3})
    footer()
    done("원데이_4_안내")

# ---------- 5. 환불규정
if not ONLY or "5" in ONLY:
    new("#FFF4F4")
    app.shape("ellipse", [620, -210, 500, 500], fill="#F8E8E8", name="원 오른위")
    app.shape("ellipse", [-290, 575, 530, 530], fill="#FFEDED", name="원 왼아래")
    brush(92, 200, "환불규정", 84, INK, name="제목")
    app.shape("line", [0, 0, 1, 1], fill=INK, name="제목 밑줄", **{"from": [0, 246], "to": [W, 246], "weight": 2})
    for i, s in enumerate(["1. 등록 마감일 전 등록 취소 시 100% 환불",
                           "2. 등록 마감일로부터 교육 시작 전 취소시 50% 환불",
                           "3. 교육 당일 취소시 환불 불가"]):
        app.text(60, 418 + i * 58, s, 34, INK, font=SANS, weight=400, name=s[:6])
    footer()
    done("원데이_5_환불")
app.close(); app.close_server(); print("끝")
