"""멤피스(Memphis) 패턴 타일 생성 — 포토샵 '100px 타일 + Edit>Fill 패턴(Script: Brick Fill)' 대용.
PhotoCraft에는 Brick Fill 스크립트가 없어서, 한 줄씩 반 칸(cell/2) 밀린 벽돌 배치를 타일 안에 미리 그린다.
타일 = cell × (cell*2): 윗줄은 그대로, 아랫줄은 cell/2만큼 오른쪽으로 밀어 감싸기(wrap) → 이어 붙여도 이음매 없음.
도형: 속 빈 원·속 빈 마름모·속 빈 삼각형·점·사선·물결선 (튜토리얼 예시 배치).

usage: python -X utf8 make_memphis.py OUT.png [--cell 100] [--bg "#010C39"] [--transparent] [--line 3] [--ss 4]
"""
import argparse
import math
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--cell", type=int, default=100, help="튜토리얼 타일 크기(px)")
ap.add_argument("--bg", default="#010C39", help="배경색(튜토리얼 남색)")
ap.add_argument("--transparent", action="store_true", help="배경 투명(포토샵 '배경 눈 끄고 패턴 정의')")
ap.add_argument("--line", type=float, default=2.5, help="도형 선 굵기(px)")
ap.add_argument("--ss", type=int, default=4, help="안티앨리어싱 배율")
a = ap.parse_args()

C, S, LW = a.cell, a.ss, a.line
W, H = C * S, C * 2 * S
bg = (0, 0, 0, 0) if a.transparent else a.bg
img = Image.new("RGBA", (W, H), bg)
d = ImageDraw.Draw(img)
lw = max(1, round(LW * S))

# (도형, 칸 안 위치 0..1, 크기 비율, 색) — 색은 튜토리얼 완성본에서 눈으로 뽑은 값
SHAPES = [
    ("diamond", (0.80, 0.12), 0.08, "#FF00FF"),
    ("dot",     (0.40, 0.33), 0.035, "#FFFF4E"),
    ("triangle", (0.70, 0.55), 0.09, "#5B3FD0"),
    ("line",    (0.90, 0.55), 0.10, "#1F6FB5"),
    ("circle",  (0.22, 0.80), 0.09, "#FF4D7D"),
    ("squiggle", (0.10, 0.40), 0.11, "#A6A63A"),
]


def draw_shape(kind, cx, cy, r, col):
    if kind == "circle":
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=lw)
    elif kind == "dot":
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    elif kind == "diamond":
        pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
        d.line(pts + [pts[0]], fill=col, width=lw, joint="curve")
    elif kind == "triangle":
        pts = [(cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))) for a0 in (-90, 30, 150)]
        d.line(pts + [pts[0]], fill=col, width=lw, joint="curve")
    elif kind == "line":
        d.line([(cx - r * 0.6, cy + r), (cx + r * 0.6, cy - r)], fill=col, width=lw)
    elif kind == "squiggle":
        pts = [(cx - r * 0.7 + i * r * 1.4 / 20, cy - r + i * 2 * r / 20 + math.sin(i / 20 * 3 * math.pi) * r * 0.25)
               for i in range(21)]
        d.line(pts, fill=col, width=max(1, lw // 2 + 1), joint="curve")


def stamp(ox, oy):
    """한 칸을 (ox,oy)에 찍되, 타일 경계를 넘으면 반대편에도 찍어 seamless."""
    for kind, (fx, fy), fr, col in SHAPES:
        cx, cy, r = ox + fx * C * S, oy + fy * C * S, fr * C * S
        for dx in (-W, 0, W):
            for dy in (-H, 0, H):
                draw_shape(kind, cx + dx, cy + dy, r, col)


stamp(0, 0)                 # 윗줄
stamp(C * S // 2, C * S)    # 아랫줄: 반 칸 밀림 = Brick Fill
img = img.resize((C, C * 2), Image.LANCZOS)
img.save(a.out)
print(a.out, img.size)
