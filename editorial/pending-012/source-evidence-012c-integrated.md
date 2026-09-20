# 012c图文联合检查

2026-09-20。三题六篇MDX已插入12张响应式计算SVG，每篇picture按600px切换移动/桌面图；有本地化alt、figcaption和明确固有尺寸。figure-insertion-012c.json与.patch记录精确新增块，删除该块可逐字节恢复48ea780提交中已核的原稿，未改公式、程序、引用或答案。

当前55项实际MDX计算/双语检查全部通过：normalizing-flows18、realnvp17、stylegan20。另14项当前图数据/几何检查通过，总69项。六篇实际生产schema、MDX/KaTeX、literal表达式及文案模式扫描通过。正文仍为written，不因插图直接升级checked；这些都不是正式生产路径候选测试。

图的数值和实看记录在source-evidence-012c-figures.md；18个独立图片浏览器组合已通过，实际查看三题zh390/en1536共6张最终图。没有拿独立图片容器代替完整文章页体验验收。早期drafts/figures检查点对应插图前文章，按历史读取；当前checkpoint-012c-integrated.json绑定插图后的文件与报告。

尚待：准备实际生产路径正式测试与隔离候选，真实通过后冻结，再登记文章/Source/目标/测验/关联和审校，最后完整构建、链接/搜索和实际双语页面验证。没有新注册或新增出版，558主题/1116篇不变。compose-style-flow-drafts.py、insert-style-flow-figures.py已应用，禁止重跑覆盖。三处图修正保全于figure-revisions-012c；旧WGAN冻结后修正继续保留。
