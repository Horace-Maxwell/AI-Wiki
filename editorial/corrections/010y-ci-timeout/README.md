# 010y CI 总时限修正

2026-09-08。主提交 `7986b40db568d228963aebf2abe5110a310bc5f0` 的 CI `34219125706` 已终止为 cancelled，不再是运行中。check job `102037824436` 的 GitHub 注释明确记录超过 15 分钟总执行上限；此前步骤成功，浏览器检查阶段被取消。完整日志、终态、job 与注释分别保存在本目录，不将取消写成断言失败或通过。

只将 `.github/workflows/check.yml` 中 check job 的 `timeout-minutes` 从 15 改为 30，保留全部步骤、固定 action、另一个 job 的时限，以及 Playwright 单项 30,000 毫秒超时。`check.before.yml.txt` 保存原字节，`change.diff` 保存准确差异，`validation.json` 记录一处替换的完整字节比对。原配置备份及 diff 的空白是证据，不清洗。

修正增加完整检查可以使用的总时间，不证明浏览器测试本身通过。需要新提交触发 CI 并核实同一 SHA 的终态；不能拿旧提交的成功替代，也不重跑仍含 15 分钟上限的被取消版本。
