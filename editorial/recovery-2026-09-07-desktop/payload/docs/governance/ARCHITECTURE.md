# 内容与网站架构契约

运行时与编辑数据使用仓库内唯一来源，不在线拼凑正文。依赖版本以 [package.json](../../package.json) 和锁文件为准；本文件不声称这些是最新版本。

## 权威接口

| 内容 | 权威位置与约束 |
|---|---|
| Topic、Source、TimelineEvent 等类型 | [src/lib/types.ts](../../src/lib/types.ts)；新增字段先定义兼容语义 |
| Article 字段与状态 | [src/content.config.ts](../../src/content.config.ts)；zh/en 各一篇，written/checked 与记录一致 |
| 主题及配额 | [catalogue.txt](../../src/data/catalogue.txt)、[volumes.ts](../../src/data/volumes.ts)；稳定 ID，不重复归属 |
| 目标、别名、先修、关联 | [topic-guides.json](../../src/data/topic-guides.json)、[aliases.json](../../src/data/aliases.json)、[relationships.ts](../../src/data/relationships.ts) |
| 引用和事件 | [sources.ts](../../src/data/sources.ts)、[timeline.ts](../../src/data/timeline.ts)；所有 ID 可解析，可选日期缺失用 undefined 而非 null |
| 审校和测验 | [reviews.json](../../src/data/reviews.json)、[checks.ts](../../src/data/checks.ts)；最终文件 SHA 绑定，双语对应 |
| 实验、路线、项目 | [labs.ts](../../src/data/labs.ts)、[paths.ts](../../src/data/paths.ts)、[projects.json](../../src/data/projects.json) |
| 学习记录 | [progress.ts](../../src/lib/progress.ts)；版本化，拒绝错误输入且存储失败不阻塞阅读 |
| 内容门禁 | [validate-content.ts](../../scripts/validate-content.ts)；不能靠放宽规则让未完成版本通过 |

Source 现有字段没有完整日期/复用结构时，把精确版本、日期与许可细节写入双语 note 及研究记录；这不等于所有源数据字段已达首版目标。未来结构化迁移必须保留旧信息和消费者兼容性。

## 页面与资源

文章路由为 `/zh/wiki/ID/` 与 `/en/wiki/ID/`。六个主锚点固定为 `intuition`、`theory`、`implementation`、`limitations`、`exercises`、`research`，标题按类型与语言自然表达。仅对实际已出版双语文件生成文章入口；未写主题链接到相应语言目录 `?q=ID#ID`，不能链接不存在的文章。

正文、目录和引用预渲染；实验和搜索按需加载。搜索分别建双语索引并加入双语术语与缩写。知识图默认当前邻域，先修/相关/历史影响语义保持独立。浏览器实验必须进行真实小规模计算；组件改动要检查读屏标签、键盘和重置。

遵循 [设计基准](../DESIGN.md)：浅色、蓝色强调、可读无衬线、清晰导航与正文。正文不能用工程内部状态占据学习流程。公式/代码/宽表可局部滚动，但不得撑宽整页；打印、减少动态效果和存储故障仍可读。

任何数据或存储格式迁移要写出旧输入、新输入、兼容策略与回归证据。避免为了记录编辑过程把临时脚本、日志或依赖上传到页面资源中。
