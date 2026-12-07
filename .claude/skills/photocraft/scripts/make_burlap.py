"""삼베(burlap) 질감 타일 생성 — 포토샵 'Artist Surfaces > Burlap' 패턴 대용.
가로·세로 실이 번갈아 겹치는 평직, 실마다 굵기·밝기가 조금씩 다름. 이어 붙여도 이음매 없음(seamless).

usage: python -X utf8 make_burlap.py OUT.png [--size 240] [--thread 6] [--seed 3] [--relief 0.45]
"""
import argparse
import numpy as np
from PIL import Image, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--size", type=int, default=240)
ap.add_argument("--thread", type=int, default=6)
ap.add_argument("--seed", type=int, default=3)
ap.add_argument("--relief", type=float, default=0.45, help="엠보스(오톨도톨) 섞는 비율 0~1")
a = ap.parse_args()
rng = np.random.default_rng(a.seed)
N, T = a.size, a.thread
assert N % (2 * T) == 0, "size는 thread*2의 배수"

y, x = np.mgrid[0:N, 0:N]
rows, cols = N // T, N // T
row_b = rng.uniform(0.75, 1.0, rows)          # 실마다 밝기
col_b = rng.uniform(0.75, 1.0, cols)
row_w = rng.uniform(0.6, 1.0, rows)           # 실마다 굵기(채움 비율)
col_w = rng.uniform(0.6, 1.0, cols)
ri, ci = y // T, x // T
fy, fx = (y % T + 0.5) / T, (x % T + 0.5) / T   # 실 안쪽 위치 0..1

# 둥근 실 단면(가운데 밝고 가장자리 어두움) + 굵기 바깥은 틈(어둡게)
def thread(f, w):
    d = np.abs(f - 0.5) * 2 / w
    return np.where(d < 1, np.sqrt(np.clip(1 - d ** 2, 0, 1)), 0.0)

h = thread(fy, row_w[ri]) * row_b[ri]
v = thread(fx, col_w[ci]) * col_b[ci]
over = (ri + ci) % 2 == 0                     # 평직: 체크무늬로 위아래 교차
img = np.where(over, np.maximum(h, v * 0.55), np.maximum(v, h * 0.55))
# 실 길이 방향 밝기 흔들림(보풀) + 잔노이즈
img *= 0.85 + 0.15 * np.sin((x if True else 0) * 2 * np.pi / N * rng.integers(3, 7)) * np.where(over, 1, 0) \
       + 0.15 * np.sin(y * 2 * np.pi / N * rng.integers(3, 7)) * np.where(over, 0, 1)
img += rng.normal(0, 0.06, img.shape)
img = np.clip(0.42 + img * 0.58, 0, 1)

im = Image.fromarray((img * 255).astype(np.uint8), "L")
# 이음매 없이 흐리기: 3x3 타일로 붙여 흐린 뒤 가운데만
big = Image.new("L", (N * 3, N * 3))
for i in range(3):
    for j in range(3):
        big.paste(im, (i * N, j * N))
big = big.filter(ImageFilter.GaussianBlur(0.7))
if a.relief > 0:   # 왼쪽 위 빛의 엠보스를 섞어 실이 튀어나와 보이게
    emb = big.filter(ImageFilter.EMBOSS)
    big = Image.blend(big, emb, a.relief)
im = big.crop((N, N, 2 * N, 2 * N)).convert("RGB")
im.save(a.out)
print(a.out, im.size)
