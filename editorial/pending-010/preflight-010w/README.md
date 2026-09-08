# 超分辨率与图像复原数值准备

两个完整原创NumPy程序，尚未编写或发表对应正文。范围、负面结果与来源限制见 [研究记录](../../../docs/research/010-restoration-preparation.md)。

```sh
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010w -p 'test_*.py'
.venv/bin/python editorial/pending-010/preflight-010w/super_resolution.py
.venv/bin/python editorial/pending-010/preflight-010w/image_restoration.py
```

测试的有限差分帮助函数在 `test_super_resolution.py`，复原测试按模块导入它；只复制一个测试文件不构成完整检查环境。两个程序本身均可独立运行，仅依赖NumPy。

输出保存为 `sr-output.json`、`restoration-output.json`。新增局部雅可比诊断前的复原输出另存 `restoration-output-initial.json`；原字段按浮点容差核对，不覆盖原件。原型测试通过不能冒充原论文复现、正文完成、人工审校或页面验收。
