# 提示词模板

两套。第一套从零生成正视图，第二套从产品照片转透视图。

要点：**只描述结构，明确禁止文字。**

---

## 1. 正视图（从零生成）

```
Pencil sketch technical drawing on clean white paper, graphite line art,
front elevation view of a {PRODUCT}.

Structure: {用 3-5 句把结构说清，包括材质、数量、位置关系，不要用形容词堆砌}.

The {标牌位置} is completely blank with no lettering.
Light construction guide lines visible, faint thin dimension lines with
arrowheads but no numbers, soft graphite cross-hatching for shading,
hand-drawn architect sketch style, fine pencil texture, monochrome grey
graphite only, no text, no letters, no numbers, no color, no background objects.
```

**尺寸**：竖构图用 `1024x1536`，横构图用 `1536x1024`。
**质量**：`high`。

---

## 2. 透视图（从产品照片转）

图片输入用 `image1 = 产品照片`，`input_fidelity = high`。

```
Convert this product photo into a clean hand-drawn pencil sketch on white paper,
graphite line art only, no color.
Keep the exact same structure and proportions: {结构描述}.
IMPORTANT: remove every piece of lettering, branding and logo from the image.
The {标牌位置} must be completely blank with no letters at all.
Light construction guide lines, soft graphite cross-hatching for shade,
fine pencil texture, sketchbook style, clean white background,
monochrome, no text, no letters, no numbers, no color.
```

`input_fidelity = high` 能保住比例。设低了，模型会自由发挥，出来的架子跟原图不是一件东西。

---

## 3. 为什么提示词里要写 "no numbers"

尺寸线上一旦让模型标数字，数字基本是乱的（"58"" 可能变成 "5B"）。
让模型画空尺寸线，数字自己后期标 —— 或者干脆交给 CAD。

---

## 4. 常见返工点

| 现象 | 原因 | 处理 |
|---|---|---|
| 标牌上自己冒出文字 | 提示词没写死 no text | 加 `no text, no lettering, no numbers` |
| 比例和原图对不上 | `input_fidelity` 太低 | 调到 `high` |
| 画出了不存在的部件 | 结构描述不够具体 | 逐件列出来，别让模型补 |
| 画面有杂物 | 没写 `no background objects` | 补上 |
