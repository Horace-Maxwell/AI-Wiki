# 012a图文联合检查

2026-09-13；基线9f1373aec8ea1ec3f90f09f09e913c5217b9de73。单一AI作者。16张计算SVG经15项数值/几何、24响应式浏览器组合及8张代表截图实看后，已插入八篇MDX。图文联合检查仍不是正式候选或出版验收。

## 改动与保全

insert-variational-figures.py已执行一次；figure-insertion-012a.json保存8个准确插入块和前后SHA，.patch保存差异。每篇只在theory锚点前加入figure/picture/source/img/figcaption，移除该块后逐字恢复Git基线正文。未修改段落、公式、习题、代码或元数据。图片有准确桌面固有尺寸、手机资源切换、双语替代文字、标题与说明，按既有出版版式接入。

37组公式、16组解释习题及四段程序继续完整对应。先前checkpoint-012a-drafts.json和checkpoint-012a-figures.json保存插图前历史状态；不能直接用它们的旧MDX哈希证明新稿通过。当前每题validation-integrated.json才对应插图后的正文。

## 当前适用证据

- 真实MDX代码/独立数学/习题/结构共88项，四题各22项，均0 skipped。
- schema-012a-integrated.json与prose-012a-integrated.json：各8篇通过且绑定当前SHA。
- mdx-012a-integrated.txt：8篇MDX/KaTeX编译；literal-012a-integrated.txt：8篇无隐式可执行表达式。
- 元数据未变，复用aliases-012a-initial.txt；新每题检查也绑定元数据SHA并查有效先修/关联ID。
- 15项图数据/几何检查在插文后重新从实际MDX计算，数据和16张SVG仍匹配原快照与渲染器。
- figure-evidence-012a/report.json：24组合无裁切/全页溢出/HTTP或console错误；图片字节未在插文中变化，因此复用其独立图片观察。没有声称已看见正式文章路由。

插文后的目标检查总数103（88正文+15插图），而不是把24浏览器组合或旧检查重复累加成算法数量。当前内容均为written草稿；四题尚未冻结、登记Source/审校、构建、搜索索引和正式页面验收，不增加550主题/1100篇的生产计数。

下一步准备正式测试和隔离候选，以正式导入路径执行程序、登记及插图绑定检查；实际通过后才冻结原件。继续private分支，保留main现状和所有旧版本。
