# pencil-lineart-kit

把一张**纯 AI 生成的铅笔线稿**，变成一张**标牌上带着正确品牌 logo**、可以直接发给工厂或客户的图。

AI 生图擅长结构和质感，不擅长字母。这个仓库的做法是：**结构交给模型，文字交给像素。**

![before / after](examples/before.png)

---

## 核心方法

三步，顺序不能换：

1. **AI 只画结构**，标牌留空。提示词里明确写 `no text, no lettering, no numbers`。
2. **logo 用真实文件贴**。把品牌 logo 的像素按面板位置缩放/透视贴合上去，一个字母都不会错。
3. **加噪点 + 降不透明度**，让贴上去的白字看起来像铅笔画出来的，不像贴纸。

> 为什么不用模型直接画 logo？因为 "DANIEL ESTEVAN" 这种小字，生图模型十次有九次会变成乱码。客户看到乱码，整张图就废了。

## 两种贴合模式

| 模式 | 适用 | 做法 |
|---|---|---|
| `rect` | 标牌正对镜头（正视图） | 按高度比例缩放，居中贴进面板矩形 |
| `quad` | 标牌带透视倾斜（透视图） | 四角双线性映射，logo 跟着面板斜度变形 |

## 快速开始

```bash
pip install -r requirements.txt
```

```bash
# 1) 先定位标牌在哪（涂色验证法，见 docs/pitfalls.md 第 3 条）
python scripts/locate_region.py examples/before.png --rows 140,280
python scripts/locate_region.py examples/before.png --paint 135,155,871,260 --out debug.png

# 2) 正视图：矩形贴合
python scripts/composite_logo.py \
    --base examples/before.png \
    --logo your_logo.png \
    --out examples/after.png \
    --mode rect --box 135,155,871,260 --height-ratio 0.72

# 3) 透视图：四角映射
python scripts/composite_logo.py \
    --base sketch.png --logo your_logo.png --out out.png \
    --mode quad --quad 210,58,818,76,818,206,210,204 --height-ratio 0.62

# 4) 去掉生图模型自带的角标水印
python scripts/strip_watermark.py out.png --out final.png --crop-bottom 91
```

`--height-ratio` 是 logo 内容占面板高度的比例。想让 logo 大一点就调高，0.5–0.75 之间通常最自然。

## 脚本

| 文件 | 作用 |
|---|---|
| `scripts/composite_logo.py` | 把 logo 像素贴到线稿上（`rect` / `quad` 两种模式） |
| `scripts/strip_watermark.py` | 去角标水印。**默认裁空白边**，不裁不行时才用纹理修补 |
| `scripts/locate_region.py` | 找面板的像素坐标；行扫描 + 涂色验证 |

## 踩过的坑

全部写在 [docs/pitfalls.md](docs/pitfalls.md)，四条都踩过：

1. 文字不要交给生图模型
2. 图像库的 `clip` 坐标 ≠ 图像像素坐标
3. 验证区域对不对，**涂色看图**比读数字可靠
4. 水印在空白页边时，**裁切永远优于修补**

## 提示词

正视图 / 透视图两套模板在 [prompts/prompts.md](prompts/prompts.md)，直接抄。

## 目录

```
pencil-lineart-kit/
├── scripts/          三个可复用脚本
├── prompts/          提示词模板
├── examples/         脱敏示例（before / after）
└── docs/             踩坑记录
```

## 关于示例

`examples/` 里的图来自一个真实的家具项目，**品牌信息已替换为占位 logo**（YOUR BRAND / LOGO PLACEHOLDER）。真实客户 logo 和需求文档不在仓库内。

## License

MIT
