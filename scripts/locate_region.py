#!/usr/bin/env python3
"""
locate_region.py

在图片里找"要贴合的那块面板"的像素坐标。

为什么需要这个脚本：
  图像库的 clip 坐标（如 get_pixmap(clip=...)）和图像真实像素坐标常常不是 1:1，
  拿渲染坐标反推像素会全错。定位必须直接在像素空间做。

两个动作：
  --rows     按行统计暗像素，打印直方图，肉眼找面板的上下边界
  --paint    把假设的区域涂成半透明红，存一张调试图自己看
             这是最可靠的验证办法 —— 看图比读数字准。

用法：
  python locate_region.py img.png --rows 30,260
  python locate_region.py img.png --paint 210,58,818,206 --out debug.png
  python locate_region.py img.png --rows 30,260 --thresh 175 --step 2

依赖：pip install Pillow
"""

import argparse

from PIL import Image


def scan_rows(img: Image.Image, y0: int, y1: int, thresh: int, step: int, x_range):
    g = img.convert("L")
    w, h = g.size
    px = g.load()
    xa, xb = x_range if x_range else (0, w)
    for y in range(y0, min(y1, h), step):
        c = sum(1 for x in range(xa, xb) if px[x, y] < thresh)
        bar = "#" * min(80, c // 4)
        print(f"{y:5d} {c:5d} {bar}")


def paint(img: Image.Image, rect, out: str):
    x0, y0, x1, y1 = rect
    w, h = img.size
    px = img.load()
    for y in range(max(0, y0), min(y1, h)):
        for x in range(max(0, x0), min(x1, w)):
            r, g, b = px[x, y][:3]
            px[x, y] = (int(r * 0.55 + 255 * 0.45), int(g * 0.75), int(b * 0.75))
    img.save(out)
    print("saved", out)


def main():
    ap = argparse.ArgumentParser(description="定位线稿里要贴合的面板区域")
    ap.add_argument("input")
    ap.add_argument("--rows", help="行扫描范围 y0,y1")
    ap.add_argument("--thresh", type=int, default=175, help="判为暗像素的亮度阈值")
    ap.add_argument("--step", type=int, default=2)
    ap.add_argument("--x-range", help="行扫描的 x 范围 x0,x1")
    ap.add_argument("--paint", help="涂色验证：x0,y0,x1,y1")
    ap.add_argument("--out", default="debug.png")
    args = ap.parse_args()

    img = Image.open(args.input).convert("RGB")

    if args.rows:
        y0, y1 = (int(v) for v in args.rows.split(","))
        xr = tuple(int(v) for v in args.x_range.split(",")) if args.x_range else None
        scan_rows(img, y0, y1, args.thresh, args.step, xr)

    if args.paint:
        rect = tuple(int(v) for v in args.paint.split(","))
        paint(img, rect, args.out)


if __name__ == "__main__":
    main()
