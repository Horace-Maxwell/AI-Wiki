# 第3批博弈主题：已迁入的原始草稿快照

这三对草稿已迁入正式正文，与新写的minimax一起完成本轮复核。正式文章位于`src/content/articles/{en,zh}/`；本目录保留迁移前的原始字节与`review: written`状态，作为历史快照，**不重复计入114个主题或228篇正文**。后续修订以正式路径为准。[迁移清单](migration.json)记录对应路径与哈希，并确认代码、显示公式及忽略空白后的练习内容一致。

- `alpha-beta/`：7项草稿检查通过；另一Codex代理另查10800组非等深/窗口案例和360棵非恒值完美排序树，未发现实质问题。
- `expectimax/`：8项草稿检查通过。交叉检查发现策略参照把不同剩余深度的共享节点错误地绑定为同一动作，已按`(node, remaining_depth)`修复，加入13/2与9/2的DAG回归例。生产示例代码不受影响。
- `game-evaluation-functions/`：8项草稿检查通过；另一Codex代理独立重算误差/后悔值表，另查1296组叶值扰动，未发现实质问题。

以上是原始草稿阶段的Codex技术检查，不是人类专家同行评审。正式版本另经来源注册、主代理整合、双语复读、全站构建与浏览器验收，详情见[研究记录](../../docs/research/003-game-search.md)。这里仅保存本项目原创正文、代码、测试和来源元数据；外部论文的PDF与截图没有复制入库。

从仓库根目录运行草稿检查：

```sh
python3 -m unittest discover -s drafts/003-games/alpha-beta -p 'test_alpha_beta_search_articles.py'
python3 drafts/003-games/expectimax/run_draft_tests.py
python3 -m unittest discover -s drafts/003-games/game-evaluation-functions -p 'test_game_evaluation_search_articles.py'
```

`manifest.json`保持首次保存时的状态与SHA-256，描述当时尚未发布的快照；当前迁移状态以`migration.json`为准。原文件保留便于逐项比较，网站内容集合不会读取本目录。正式版本修复了部分MDX标签排版、英文空格与手机表头，审校状态在实际核对后更新。
