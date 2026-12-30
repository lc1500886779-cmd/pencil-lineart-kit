#!/usr/bin/env python3
"""
strip_watermark.py

去掉图片边角的水印。默认策略：裁掉水印所在的空白页边。

为什么默认是裁切而不是修补：
  水印落在空白页边时，裁切是零损失的 —— 画面内容一个像素都不动。
  修补（拿邻近纹理盖）一定会留下边界重影，纸面越干净越明显。

用法：
  # 裁掉底部 91 像素（最常用）
  python strip_watermark.py in.png --out out.png --crop-bottom 91

  # 裁四条边（哪条有水印裁哪条）
  python strip_watermark.py in.png --out out.png --crop-bottom 91 --crop-top 0 --crop-left 0 --crop-right 0

  # 实在不能裁时，用邻近纸面纹理覆盖水印矩形（会留轻微痕迹）
  python strip_watermark.py in.png --out out.png --patch 845,1450,1024,1536 --shift 210

依赖：pip install Pillow
"""

import argparse

from PIL import Image, ImageDraw, ImageFilter


def crop(img: Image.Image, top: int, bottom: int, left: int, right: int):
    w, h = img.size
    return img.crop((left, top, w - right, h - bottom))


def patch(img: Image.Image, rect, shift: int, feather: int = 10):
    """用同 x、向上 shift 像素的干净纹理覆盖 rect。"""
    x0, y0, x1, y1 = rect
    w, h = img.size
    x1, y1 = min(x1, w), min(y1, h)
    src = img.crop((x0, y0 - shift, x1, y1 - shift))

    mask = Image.new("L", (x1 - x0, y1 - y0), 255)
    d = ImageDraw.Draw(mask)
    for i in range(feather):
        v = int(255 * i / feather)
        d.rectangle([i, i, x1 - x0 - 1 - i, y1 - y0 - 1 - i], outline=v, width=1)
    mask = mask.filter(ImageFilter.GaussianBlur(3))

    img.paste(src, (x0, y0), mask)
    return img


def main():
    ap = argparse.ArgumentParser(description="去掉图片边角的水印")
    ap.add_argument("input")
    ap.add_argument("--out", required=True)
    ap.add_argument("--crop-bottom", type=int, default=0)
    ap.add_argument("--crop-top", type=int, default=0)
    ap.add_argument("--crop-left", type=int, default=0)
    ap.add_argument("--crop-right", type=int, default=0)
    ap.add_argument("--patch", help="修补模式：x0,y0,x1,y1（不裁切时用）")
    ap.add_argument("--shift", type=int, default=210, help="修补模式：源纹理上移像素数")
    args = ap.parse_args()

    img = Image.open(args.input).convert("RGB")
    before = img.size

    if args.patch:
        rect = tuple(int(v) for v in args.patch.split(","))
        img = patch(img, rect, args.shift)

    if any([args.crop_bottom, args.crop_top, args.crop_left, args.crop_right]):
        img = crop(img, args.crop_top, args.crop_bottom, args.crop_left, args.crop_right)

    img.save(args.out)
    print(f"{before} -> {img.size}  saved {args.out}")


if __name__ == "__main__":
    main()
