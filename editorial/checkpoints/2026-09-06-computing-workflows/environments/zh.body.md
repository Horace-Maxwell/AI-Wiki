<h2 id="intuition">已经激活的环境，也可能不是需要的环境</h2>

终端提示出现 `.venv`，NumPy 也能导入，同事的笔记本却仍然运行失败。提示符只是线索：解释器可能是另一个补丁版本，笔记本可能使用另一内核，需要的库也可能未装在真正执行代码的环境里。

AI Wiki 示例的本地参照是 CPython 3.12.4、NumPy 1.26.4、pandas 2.2.3。仓库的 `requirements-examples.txt` 还固定了四个支持发行包。该包清单不会安装或固定 Python 可执行文件。另一个 CPython 3.12 补丁版可以是经过单独验证的有效环境，同时不同于这份精确参照。

我们将检查运行中的解释器、比较声明版本、真正创建一个空的临时虚拟环境，再运行小型数值与表格任务。这些检查回答不同问题，任何单项都不代表全部实验已经可复现。

<h2 id="theory">区分隔离、身份和行为</h2>

### 虚拟环境基于已有解释器创建

Python `venv` 基于已有 Python 安装建立环境，使用独立的包安装目录，默认排除系统 site packages。激活改变 shell 查找命令的路径；直接使用环境内 Python 路径同样有效。文档给出的运行时判断是 `sys.prefix != sys.base_prefix`，不是只相信提示符或 `VIRTUAL_ENV`。通常应在目标位置重建环境，而非把目录当成可移植文件夹复制。[Python venv](https://docs.python.org/3.12/library/venv.html)

创建 venv 不会替你选择另一个 Python 版本，也不会自动安装 NumPy；它也不隔离内核、文件系统、GPU 驱动或网络服务。本章使用 Python 虚拟环境，没有构建或运行容器。

### 版本固定描述安装要求

参考包清单为：

| 发行包 | 版本 |
|---|---|
| numpy | 1.26.4 |
| pandas | 2.2.3 |
| python-dateutil | 2.9.0.post0 |
| pytz | 2026.2 |
| six | 1.16.0 |
| tzdata | 2024.1 |

只固定顶层包，还会留下间接依赖变化的空间。固定所有要求的发行包可以进一步缩小变化；产物哈希再约束下载的文件，保留合适的 wheel 也有助于在索引不可用时安装。编译好的 wheel 可能依赖平台。项目这份固定版本文本没有产物哈希，也不是完整的跨平台环境锁。[pip 可重复安装](https://pip.pypa.io/en/stable/topics/repeatable-installs/)

本例精确比较字符串。令 R 包含 Python 实现、Python 版本及六个选定发行包的期望字段/值对，O 包含对应的实测对。差集定位未匹配的期望项，报告还附上各项实测值：

$$\Delta=R\setminus O,\qquad \mathrm{matches\ reference}\iff\Delta=\varnothing.$$

差集为空才匹配参照，其中也包括 Python 实现与补丁版本。这是对声明子集的身份核对，不是依赖求解，也不判断所有不同版本都不兼容。额外安装的发行包不在比较范围内。

### 元数据相容不等于实际执行

`importlib.metadata` 读取已安装发行包元数据。发行包名称未必等于导入名，例如 `python-dateutil` 是发行包标识。发现元数据，并不证明扩展能成功导入或某个数值操作能运行。[包元数据](https://docs.python.org/3.12/library/importlib.metadata.html)

`python -m pip check` 检查已安装发行包是否满足其声明依赖，不运行项目测试。应另用冒烟测试执行项目实际需要的行为。[pip check](https://pip.pypa.io/en/stable/cli/pip_check/)

本例解一个条件良好的线性系统，并处理可空整数列：

$$\begin{pmatrix}2&1\\1&2\end{pmatrix}\begin{pmatrix}x_1\\x_2\end{pmatrix}=\begin{pmatrix}3\\3\end{pmatrix},\qquad (x_1,x_2)=(1,1).$$

表格值 `[0, 缺失, 6]` 中有两个已知测量，小计为六。残差容差 `1e-12` 针对这个小系统选定，不适用于全部线性代数任务。

<h2 id="implementation">向真正运行代码的解释器取证</h2>

用目标环境的 Python 运行以下完整程序。包任务需要 NumPy 和 pandas，检查器及空环境探测只用标准库。已验证的本地环境为 Python 3.12.4、NumPy 1.26.4、pandas 2.2.3。下方输出不包含机器专属路径与补丁版本值，因此也能在另一个已测试的 CPython 3.12 环境核对。

`observe` 返回真实版本字符串、解释器路径、前缀、系统与机器信息。`audit` 接受其未经修改的结果，或符合相同声明模式的记录，返回明确差异与单独的 venv 标记；它不会修复、安装或删除包。找不到的发行包表示为 `None`。

`fresh_venv_probe` 创建后删除一个临时环境，关闭系统 site packages，不引导安装 pip。它以隔离模式直接调用该环境的 Python，不下载包。末尾合成报告有明确标注：它们展示补丁差异与缺失发行包，没有改变真实安装。

@@CODE@@

已测试环境中的输出：

@@OUTPUT@@

新环境使用相同 Python 版本，却没有安装 NumPy、pandas，说明解释器选择与包安装是两件事。数值与表格任务在原环境里运行，并通过规定检查。合成差异列表里的 `None` 表示缺少元数据，不是版本零。

交互式查看真实机器报告，可以求值 `audit(observe())`；`main()` 也返回观测字段和审计结果。Ubuntu 上另一个 3.12 补丁解释器，即使任务通过，也会正确报告它与 3.12.4 的差异。可移植输出不表示所有主机都匹配参照。

为新项目重建环境时，先从目标 Python 可执行文件创建环境，再使用环境内解释器安装，例如 `path/to/environment/python -m pip install -r requirements-examples.txt`；Windows 与 POSIX 的可执行文件路径不同。直接调用 shell 里另一条路径上的 `pip`，可能指向其他解释器。安装后运行该解释器的 `-m pip check` 及项目相关测试。这些是重建说明，上面程序不执行安装。

设要求查询 q 个发行包，显式比较因包名排序需要 `O(q log q)` 工作，返回状态占 `O(q)`。元数据发现与创建 venv 还涉及文件系统操作，成本取决于实际安装；本例工作负载规模固定。这些记账不表示环境创建是常数时间，也不认证下载速度。

<h2 id="limitations">通过审计，只得到规定范围内的证据</h2>

参照清单不是全部已安装包的目录。相等检查不包含 pip 自身版本，也不检查依赖约束表达式、wheel 哈希、构建参数、共享库或驱动。系统和机器信息会记录，但不判断必须相等。元数据可能过时，同名本地导入也可能不同于元数据描述的已安装发行包；遇到这类问题，要检查真正导入的位置。

冒烟测试只覆盖一次求解和一次可空归约，不能证明所有 NumPy、pandas 操作有效、任务很快，或长时间随机训练输出相同。应针对真实项目重要的行为补上测试，包括数值容差与数据不变量。

固定版本与不可变产物有助于重建，但成功安装还需要兼容的解释器与平台构建。把需求来源与已测解释器信息纳入版本控制，重建可丢弃的环境，并单独保留必要的外部产物。环境文件夹不能替代这份配方。

本例使用可信本地工具及自己写的短探测程序。虚拟环境管理 Python 包，不是运行不可信代码的安全边界。

<h2 id="exercises">按检查的实际能力解读结果</h2>

1. <strong>解释空环境。</strong>为什么临时 venv 保留 Python 版本，却没有 NumPy 和 pandas？

<details>
<summary>区分解释器和包目录</summary>

<strong>答案：</strong>它基于当前解释器创建独立包目录，并排除系统 site packages；程序没有往里面安装包。选择 Python 版本与安装发行包是不同步骤。

</details>

2. <strong>解释补丁差异。</strong>实测解释器为 CPython 3.12.5，参照为 3.12.4，本程序得出什么结论？

<details>
<summary>身份相同强于兼容</summary>

<strong>答案：</strong>列出 Python 差异，并报告不匹配精确参照；不推断 3.12.5 不兼容。应运行所需测试，适当时将该解释器记录为另一个经验证的环境。

</details>

3. <strong>组合检查。</strong>`pip check` 成功，但编译包导入失败，矛盾吗？

<details>
<summary>元数据和加载是不同操作</summary>

<strong>答案：</strong>不矛盾。声明的包依赖可以满足，二进制加载或应用操作却失败。用真实环境的解释器复现导入和工作负载故障；元数据检查不是测试套件。

</details>

4. <strong>加强重建配方。</strong>含六个 `==` 版本的文件，会保存 Python、包产物字节与 GPU 驱动吗？

<details>
<summary>找出固定版本没有指向的东西</summary>

<strong>答案：</strong>不会。它要求六个发行包版本。解释器需要另行记录；哈希与保留的平台适配产物约束包字节；相关系统和驱动也需要自己的记录。本章没有运行 GPU 或容器实验。

</details>

<h2 id="research">把安装记录与可执行检查放在一起</h2>

[venv 参考](https://docs.python.org/3.12/library/venv.html)解释包隔离与解释器身份；[pip 安装指南](https://pip.pypa.io/en/stable/topics/repeatable-installs/)区分版本固定、产物哈希和保留的安装包集合。[包元数据](https://docs.python.org/3.12/library/importlib.metadata.html)与 [pip check](https://pip.pypa.io/en/stable/cli/pip_check/)提供可观察的安装事实，工作负载测试则提供另一种证据。

[Git 与实验复现](/zh/catalogue/?q=git-reproducibility#git-reproducibility)讨论源码和产物身份，[数值代码测试](/zh/catalogue/?q=testing-numerical-code#testing-numerical-code)讨论怎样选择有意义的结果检查。结合这些部分，才能把“在我机器上能跑”变成别人可以检查、测试的配方。
