"""Build deterministic downloadable project packages from repository-owned sources."""
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
projects = json.loads((root/'src/data/projects.json').read_text())
output = root/'public/projects'
output.mkdir(exist_ok=True, parents=True)
code = (root/'projects/aiwiki_projects.py').read_bytes()
for project in projects:
    readme = f"""# {project['title']['zh']} / {project['title']['en']}

Python 3.10+，仅使用标准库。Python 3.10+, standard library only.

运行 / Run:
    python3 aiwiki_projects.py --project {project['id']} --seed 42

目标 / Goal:
{project['goal']['zh']}
{project['goal']['en']}

数据 / Data:
{project['data']['zh']}
{project['data']['en']}

练习 / Task:
{project['task']['zh']}
{project['task']['en']}

验收 / Assessment:
1. 能在相同环境与种子下重跑基线。Rerun the baseline with the same environment and seed.
2. 正确解释指标与数据划分。Explain the metrics and data split.
3. 完成上述主题练习并记录失败案例。Complete the task above and record failure cases.
4. 提交结果、环境版本和复现命令。Provide results, environment versions, and reproduction commands.

这些结果仅用于小规模教学，不能作为真实行业表现或论文复现的证据。
These small teaching results do not establish real-world performance or replication of a published benchmark.
"""
    with ZipFile(output/f"{project['id']}.zip", 'w') as archive:
        for filename, content in [('README.md', readme.encode()), ('aiwiki_projects.py', code)]:
            info = ZipInfo(filename, date_time=(2026, 9, 4, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, content)
print(f'Packaged {len(projects)} reproducible teaching projects.')
