"""말풍선(타원 + 뿔 꼬리) path knots — speech_bubble_check 견본(검증 2026-11-24).
app.shape("path", [0,0,W,H], fill=..., path={"subpaths":[{"closed":True,"knots":bubble_path(...)}]})
꼬리 밑점은 시계방향(y아래 기준 각도 증가) 순서: tail=[먼저 만나는 밑점, 끝점, 나중 밑점]."""
import math
def bubble_path(cx, cy, rx, ry, tail, a0=None, a1=None):
    """타원 + 뿔 꼬리 knots. tail=[밑점1(시계방향 먼저), 끝점, 밑점2]; a0,a1 = 밑점 각도(도, y아래 기준 시계방향)."""
    def ang(p):
        return math.degrees(math.atan2((p[1]-cy)/ry, (p[0]-cx)/rx)) % 360
    if a0 is None: a0 = ang(tail[0])
    if a1 is None: a1 = ang(tail[2])
    angs = [a0, a1] + [a for a in range(0, 360, 15) if not (a0 - 4 <= a <= a1 + 4)]
    angs = sorted(set(angs), key=lambda a: (a - a1) % 360)  # start at a1, go round to a0
    n = len(angs)
    def P(a):
        t = math.radians(a); return (cx + rx*math.cos(t), cy + ry*math.sin(t))
    def D(a):
        t = math.radians(a); return (-rx*math.sin(t), ry*math.cos(t))
    knots = []
    for i, a in enumerate(angs):
        p = P(a); d = D(a)
        prev = angs[i-1]; nxt = angs[(i+1) % n]
        dprev = math.radians((a - prev) % 360); dnext = math.radians((nxt - a) % 360)
        kin = 4/3*math.tan(dprev/4); kout = 4/3*math.tan(dnext/4)
        i_h = [p[0]-kin*d[0], p[1]-kin*d[1]]; o_h = [p[0]+kout*d[0], p[1]+kout*d[1]]
        if a == a0: o_h = list(p)   # 꼬리로 꺾이는 점
        if a == a1: i_h = list(p)
        knots.append({"anchor": [p[0], p[1]], "in": i_h, "out": o_h})
        if a == a0:
            knots.append(list(tail[1]))
    return knots
