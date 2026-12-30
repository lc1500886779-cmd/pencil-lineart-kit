# 示例

`before.png`：AI 生成的铅笔线稿，标牌留空。

`after.png`：用 `scripts/composite_logo.py` 把占位 logo 贴上去的结果。

```bash
python scripts/composite_logo.py \
    --base examples/before.png \
    --logo placeholder_logo.png \
    --out examples/after.png \
    --mode rect --box 135,155,871,260 --height-ratio 0.72
```

> 原案例是真实客户项目，品牌信息已替换为占位 logo。
