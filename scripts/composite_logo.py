#!/usr/bin/env python3
"""
composite_logo.py

把真实 logo 的像素合成到线稿上，而不是让生图模型去"画"文字。

两种模式：
  rect  标牌是正对镜头的矩形 —— 按高度比例缩放后居中贴合
  quad  标牌带透视倾斜 —— 用四角双线性映射，让 logo 跟着斜度变形

用法：
  # 矩形贴合：标牌区域 x0,y0,x1,y1
  python composite_logo.py --base sketch.png --logo logo.png --out out.png \
      --mode rect --box 135,155,871,260 --height-ratio 0.72

  # 四角贴合：左上,右上,右下,左下
  python composite_logo.py --base sketch.png --logo logo.png --out out.png \
      --mode quad --quad 210,58,818,76,818,206,210,204 --height-ratio 0.62

依赖：pip install Pillow
"""

import argparse
import random

from PIL import Image

# logo 图里真正的"内容"边界（白字范围）。默认自动探测。
def detect_logo_bbox(img: Image.Image, thresh: int = 70):
    g = img.convert("L")
    w, h = g.size
    px = g.load()
    xs, ys = [], []
    for y in range(h):
        for x in range(w):
            if px[x, y] > thresh:
                xs.append(x)
                ys.append(y)
    if not xs:
        raise SystemExit("logo 图里没找到亮色像素，检查 --logo-thresh")
    return min(xs), min(ys), max(xs), max(ys)


def composite_rect(base: Image.Image, logo: Image.Image, bbox, box, height_ratio, opacity, noise, v_center):
    """矩形贴合：logo 内容按高度比例缩放到 box 内并居中。"""
    bx0, by0, bx1, by1 = bbox
    lw, lh = bx1 - bx0 + 1, by1 - by0 + 1
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0

    th = max(1, int(bh * height_ratio))
    tw = max(1, int(round(lw * th / lh)))
    if tw > bw * 0.95:  # 太宽就按宽度收
        tw = int(bw * 0.95)
        th = max(1, int(round(lh * tw / lw)))

    tx0 = x0 + (bw - tw) // 2
    ty0 = y0 + int((bh - th) * v_center)

    crop = logo.crop((bx0, by0, bx1 + 1, by1 + 1)).resize((tw, th), Image.LANCZOS)
    return _blend(base, crop, tx0, ty0, opacity, noise)


def composite_quad(base: Image.Image, logo: Image.Image, bbox, quad, height_ratio, opacity, noise, v_center):
    """四角映射：把 logo 的内容矩形双线性映射到四角四边形上。"""
    bx0, by0, bx1, by1 = bbox
    lw, lh = bx1 - bx0 + 1, by1 - by0 + 1
    TL, TR, BR, BL = quad

    # 面板的平均宽高（像素），用于换算 logo 占比
    pw = abs(TR[0] - TL[0])
    ph = ((BR[1] - TR[1]) + (BL[1] - TL[1])) / 2

    th_ratio = height_ratio
    tw_ratio = height_ratio * ph * (lw / lh) / pw
    v0 = v_center - th_ratio / 2
    v1 = v_center + th_ratio / 2
    u0 = 0.5 - tw_ratio / 2
    u1 = 0.5 + tw_ratio / 2

    lg = logo.convert("L")
    lpx = lg.load()
    bpx = base.load()
    acc = {}

    for fy in range(lh):
        v = v0 + (fy + 0.5) / lh * (v1 - v0)
        for fx in range(lw):
            L = lpx[bx0 + fx, by0 + fy]
            if L < 45:
                continue
            u = u0 + (fx + 0.5) / lw * (u1 - u0)
            X = (1 - u) * (1 - v) * TL[0] + u * (1 - v) * TR[0] + u * v * BR[0] + (1 - u) * v * BL[0]
            Y = (1 - u) * (1 - v) * TL[1] + u * (1 - v) * TR[1] + u * v * BR[1] + (1 - u) * v * BL[1]
            k = (int(round(X)), int(round(Y)))
            cur = acc.get(k)
            if cur is None:
                acc[k] = [L, 1]
            else:
                if L > cur[0]:
                    cur[0] = L
                cur[1] += 1

    rnd = random.Random(77)
    W, H = base.size
    for (x, y), (L, _cnt) in acc.items():
        if not (0 <= x < W and 0 <= y < H):
            continue
        al = max(0.0, min(1.0, (L - 40) / 140.0)) * opacity
        al *= 1.0 - noise + noise * 2 * rnd.random()
        if (L - 40) / 140.0 > 0.85:
            al = max(al, 0.62)  # 粗笔画别被噪点吃掉
        if al <= 0.02:
            continue
        al = min(1.0, al)
        r, g, b = bpx[x, y][:3]
        val = int(r * (1 - al) + 253 * al)
        bpx[x, y] = (val, val, val)
    return base


def _blend(base: Image.Image, patch: Image.Image, x0: int, y0: int, opacity: float, noise: float):
    """矩形区域：块平均下采样 + 噪点混合，让白字像铅笔画的。"""
    rnd = random.Random(20261209)
    bw, bh = patch.size
    lg = patch.convert("L")
    lpx = lg.load()
    bpx = base.load()
    W, H = base.size

    for j in range(bh):
        for i in range(bw):
            L = lpx[i, j]
            al = max(0.0, min(1.0, (L - 45) / 150.0)) * opacity
            al *= 1.0 - noise + noise * 2 * rnd.random()
            if al <= 0.02:
                continue
            al = min(1.0, al)
            x, y = x0 + i, y0 + j
            if not (0 <= x < W and 0 <= y < H):
                continue
            r, g, b = bpx[x, y][:3]
            val = int(r * (1 - al) + 252 * al)
            bpx[x, y] = (val, val, val)
    return base


def main():
    ap = argparse.ArgumentParser(description="把真实 logo 像素合成到线稿上")
    ap.add_argument("--base", required=True, help="线稿（空白标牌）")
    ap.add_argument("--logo", required=True, help="logo 图（深底亮字最佳）")
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", choices=["rect", "quad"], required=True)
    ap.add_argument("--box", help="rect 模式：x0,y0,x1,y1")
    ap.add_argument("--quad", help="quad 模式：x0,y0,x1,y1,x2,y2,x3,y3（左上→右上→右下→左下）")
    ap.add_argument("--height-ratio", type=float, default=0.72, help="logo 内容占面板高度的比例")
    ap.add_argument("--v-center", type=float, default=0.5, help="0.5 居中，越小越靠上")
    ap.add_argument("--opacity", type=float, default=0.9)
    ap.add_argument("--noise", type=float, default=0.25)
    ap.add_argument("--logo-thresh", type=int, default=70)
    ap.add_argument("--bbox", help="手动指定 logo 内容边界 x0,y0,x1,y1，跳过自动探测")
    args = ap.parse_args()

    base = Image.open(args.base).convert("RGB")
    logo = Image.open(args.logo).convert("RGB")
    bbox = tuple(int(v) for v in args.bbox.split(",")) if args.bbox else detect_logo_bbox(logo, args.logo_thresh)

    if args.mode == "rect":
        if not args.box:
            raise SystemExit("rect 模式需要 --box")
        box = tuple(int(v) for v in args.box.split(","))
        out = composite_rect(base, logo, bbox, box, args.height_ratio, args.opacity, args.noise, args.v_center)
    else:
        if not args.quad:
            raise SystemExit("quad 模式需要 --quad")
        nums = [int(v) for v in args.quad.split(",")]
        quad = [(nums[i], nums[i + 1]) for i in range(0, 8, 2)]
        out = composite_quad(base, logo, bbox, quad, args.height_ratio, args.opacity, args.noise, args.v_center)

    out.save(args.out)
    print("saved", args.out)


if __name__ == "__main__":
    main()
