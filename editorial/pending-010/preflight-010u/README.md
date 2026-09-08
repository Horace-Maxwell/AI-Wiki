# NeRF 原型与双语初稿检查

本目录保留 NeRF 出版前的研究和数值证据；相邻 `nerf/` 已冻结原稿，正式正文在 `src/content/articles/`。最终范围见 [出版记录](../../../docs/research/010-nerf-publication.md)。完整范围、差异及剩余工作见 [研究记录](../../../docs/research/010-radiance-fields-preparation.md)。

从仓库根运行：

```sh
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010u -p 'test_nerf.py'
.venv/bin/python -m unittest discover -s tests -p 'test_nerf_ml_articles.py'
node scripts/check-draft-mdx.mjs editorial/pending-010/nerf/en.mdx editorial/pending-010/nerf/zh.mdx
.venv/bin/python scripts/render-nerf-examples.py
node scripts/check-nerf-figures.mjs
```

前两条分别检查原型与正式文章，第三条只检查 MDX/KaTeX 编译。后两条生成实际计算图，并在现有本地 4323 预览检查隔离图容器；不证明完整文章页面通过验收。浏览器截图留在 `/tmp`，可复用工具及数值数据在仓库。

`nerf-output-initial.json` 是改进概率归一化稳定性前的原始输出，保留不覆盖。`nerf-output.json` 对应当前程序；跨环境用容差验证数值，不采用浮点字典的逐位相等比较。`figure-initial-failure.json` 保留首轮英文手机字体越界，最终结果另存。任何新修改都需要新的检查证据，不能只刷新本目录旧快照的 SHA。

原 `test_nerf_drafts.py` 和 `validation.json` 保留初稿只有三项来源、written 状态时的证据；后续增加日期来源、完成冻结和中文标记纠错后，不再拿它们验证现行出版状态，也不改写旧测试使旧快照看起来仍适用。当前以正式套件和出版验证记录为准。
