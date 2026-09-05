# 第3批博弈主题：待整合草稿

这些原创双语草稿用于保存下一阶段的工作，**尚未发布，不计入110个主题或220篇正文**。源文件保持`review: written`，没有登记到已发布内容、学习关系或审校计数中。只有完成主代理复核、来源注册、站内链接与页面验收后，才能移入`src/content/articles`。

- `alpha-beta/`：7项草稿检查通过；另一Codex代理另查10800组非等深/窗口案例和360棵非恒值完美排序树，未发现实质问题。
- `expectimax/`：8项草稿检查通过。交叉检查发现策略参照把不同剩余深度的共享节点错误地绑定为同一动作，已按`(node, remaining_depth)`修复，加入13/2与9/2的DAG回归例。生产示例代码不受影响。
- `game-evaluation-functions/`：8项草稿检查通过；另一Codex代理独立重算误差/后悔值表，另查1296组叶值扰动，未发现实质问题。

以上是Codex技术检查，没有经过人类专家同行评审。草稿没有网站视觉验收，也不代替尚待编写的`minimax`主章。这里仅保存本项目原创正文、代码、测试和来源元数据；外部论文的PDF与截图没有复制入库。

从仓库根目录运行草稿检查：

```sh
python3 -m unittest discover -s drafts/003-games/alpha-beta -p 'test_alpha_beta_search_articles.py'
python3 drafts/003-games/expectimax/run_draft_tests.py
python3 -m unittest discover -s drafts/003-games/game-evaluation-functions -p 'test_game_evaluation_search_articles.py'
```

`manifest.json`记录首次保存的SHA-256。整合时先确认正文、例子和来源已迁入，更新构建和覆盖报告，再清理草稿副本；Git历史保留本次快照。不能直接靠更改清单将草稿计作已完成。
