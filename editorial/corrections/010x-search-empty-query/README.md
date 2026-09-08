# 搜索空结果回归：修正测试前提，保留前缀回退

2026-09-08。修正基线 `c5800b2e0c9ddf5eec4d918557dcf99426559dbf`；生产搜索文件与私有 main `0b26d960e18a6916ee7e90daaf67e07467af7f77` 相同。对应旧 CI [34212694812](https://github.com/Horace-Maxwell/AI-Wiki/actions/runs/34212694812) 已终止失败：124 项 E2E 通过、1 项失败。`ci-failed.log.gz` 保留原始失败步骤日志；完整终态快照在上层 `pending-010/ci-010x-terminal-failed.json`。不能继续把这次运行称为进行中或成功。

## 原因与证据

原测试先查 `decrease-key` 找 A*，再把 `no-such-topic-827442` 当成必定无匹配的词。Pagefind 1.5.2 会在找不到词扩展时匹配查询的最长已有前缀。该词经英文查询清理后回退到 `no`，实际返回 472 篇；新分页每次显示 40 条。旧界面可能在异步索引完成之前短暂显示空结果，旧断言因此不能证明真正没有匹配。

- 核读安装版本 `dist/pagefind/pagefind.js` 的 search 查询清理、引号分支与稳定结果 ID；缓存键没有证据表明是本次故障原因。
- 核读 [v1.5.2 search.rs](https://github.com/Pagefind/pagefind/blob/v1.5.2/pagefind_web/src/search.rs) 第206–252行 `exact_term` 和808–851行 `find_word_extensions`/词干入口：引号查询仍有词干处理，因此提示称“短语匹配”，不称字节精确匹配。
- 两份 `aiwiki-search-probe-010y*.json` 保留实际索引查询。原查询472篇，同样文本整体加双引号为0篇；`decrease-key` 为2篇，拆成 `decrease key` 为20篇；`q-learning` 为5篇，拆词为474篇。因此没有添加任意连字符替换或相似度阈值来迎合测试。

## 最终改动

`SearchDialog.tsx` 只增加双语提示：整个查询放在双引号中可按短语匹配。搜索算法、查询输入、依赖、分页和缓存保持原实现。`SearchDialog.before.tsx.txt` 保存基线原件；`change.diff` 是组件及测试的完整差异。

既有测试继续验证原始查询的40条已完成结果，再将同一文本整体加引号，核对完整空结果文案、零条链接及 `aria-busy=false`。保留 Escape 和 localStorage 不可用流程，增加提示断言及390/1536宽度截图。不删除原失败用例，不以更换一个碰巧不命中的词代替原因分析。

## 实际本地验证

- Astro check：83文件零错误/警告/提示；最终 build 成功，Pagefind索引966篇、2种语言、6筛选。
- 静态链接与公式：1036 HTML、3238展示公式通过。
- 首次修正后联合回归8项通过（20.4秒）：4项分页专测、2项视觉文章、原空结果/存储用例，以及被相同 augmentation 关键词选中的旧基础文章回归。
- 补上空结果截图和提示断言后，原用例再通过1项（2.3秒），使用同一最终构建。
- Browser plugin not available；采用现有 Playwright/已安装Chrome，自己的4324静态服务。用户4323预览及其他项目4322未被停止，未增加用户标签。
- 已实际查看英文手机分页，以及英文桌面/手机空结果截图：提示和控件完整可读、无重叠；手机无全页横向溢出。双语手机分页用例另检查控制台和pageerror为空、键盘加载40→45、PGD查询、Escape/Control+k。

`validation.json` 绑定最终文件、日志和截图哈希。截图在 `/tmp`，不是永久交付物；仓库保留测试脚本和本次证据摘要以便重新生成。此次是局部验证，不宣称全站浏览器验收；新的完整 CI 必须对应后续准确提交，旧失败不能改写为通过。正文、冻结稿、来源、审校和主题计数未因此改变。
