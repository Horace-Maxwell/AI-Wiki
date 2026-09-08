# NeRF 原型与双语初稿检查

本目录为尚未出版的研究和数值证据；正文在相邻 `nerf/`。完整范围、差异及剩余工作见 [研究记录](../../../docs/research/010-radiance-fields-preparation.md)。

从仓库根运行：

```sh
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010u -p 'test_nerf*.py'
node scripts/check-draft-mdx.mjs editorial/pending-010/nerf/en.mdx editorial/pending-010/nerf/zh.mdx
.venv/bin/python scripts/render-nerf-examples.py
node scripts/check-nerf-figures.mjs
```

前两个命令检查原型/草稿与编译。后两个生成实际计算图，并在现有本地 4323 预览检查隔离图容器；不证明完整文章页面通过验收。浏览器截图留在 `/tmp`，可复用工具及数值数据在仓库。

`nerf-output-initial.json` 是改进概率归一化稳定性前的原始输出，保留不覆盖。`nerf-output.json` 对应当前程序；跨环境用容差验证数值，不采用浮点字典的逐位相等比较。`figure-initial-failure.json` 保留首轮英文手机字体越界，最终结果另存。任何新修改都需要新的检查证据，不能只刷新本目录旧快照的 SHA。
