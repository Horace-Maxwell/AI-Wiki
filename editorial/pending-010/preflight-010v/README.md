# 三维高斯数值原型与草稿检查

本目录尚未出版。完整双语初稿在相邻 `gaussian-splatting/`，范围与来源限制见 [准备记录](../../../docs/research/010-gaussian-splatting-preparation.md)。

```sh
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010v -p 'test_gaussian*.py'
node scripts/check-draft-mdx.mjs editorial/pending-010/gaussian-splatting/en.mdx editorial/pending-010/gaussian-splatting/zh.mdx
.venv/bin/python editorial/pending-010/preflight-010v/gaussians.py
```

第一条包含 18 项核心检查与四项稿件检查，后者提取草稿程序运行。第二条仅验证 MDX/KaTeX 编译，不能证明实际页面正确。输出原件在 `gaussians-output.json`，数值按容差核对；不要求跨平台浮点字符串逐位相同。

这是给定粗略中心、已知相机与合成数据上的固定三个图元训练，全部 69 个参数有梯度。克隆/分裂/剪枝另作演示；无瓦片光栅化、真实数据或原榜单复现。配图、正式审校及完整网页验收仍待完成。
