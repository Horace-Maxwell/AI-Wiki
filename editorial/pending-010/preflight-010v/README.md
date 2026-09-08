# 三维高斯数值原型与草稿检查

本目录保留出版前证据，正式验收见 [出版记录](../../../docs/research/010-gaussian-splatting-publication.md)。冻结双语原稿在相邻 `gaussian-splatting/`，范围与来源限制见 [准备记录](../../../docs/research/010-gaussian-splatting-preparation.md)。

```sh
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010v -p 'test_gaussians.py'
.venv/bin/python -m unittest discover -s tests -p 'test_gaussian_splatting_ml_articles.py'
node scripts/check-draft-mdx.mjs editorial/pending-010/gaussian-splatting/en.mdx editorial/pending-010/gaussian-splatting/zh.mdx
.venv/bin/python editorial/pending-010/preflight-010v/gaussians.py
```

第一条运行18项核心检查，第二条运行27项正式检查并直接执行生产MDX。第三条仅验证MDX/KaTeX编译，不能证明实际页面正确。初稿22项检查的历史范围保留于原validation记录。输出原件在 `gaussians-output.json`，数值按容差核对；不要求跨平台浮点字符串逐位相同。

这是给定粗略中心、已知相机与合成数据上的固定三个图元训练，全部 69 个参数有梯度。克隆/分裂/剪枝另作演示；无瓦片光栅化、真实数据或原榜单复现。配图、正式审校及完整网页验收见出版记录，本目录旧快照保留当时范围。

旧 `test_gaussian_drafts.py` 和 `validation.json` 对应 written 初稿，保留原始状态和指纹，不再用于检查 checked 出版状态。当前正式套件直接执行生产 MDX；不要重写旧测试或刷新旧快照冒充初稿时已完成出版。
