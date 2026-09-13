# 本地旧搜索输出清理与远端产物配额

2026-09-12。提交892cf6c的CI34727351687已经终态失败：所有检查、程序、构建和浏览器步骤成功，失败仅发生在upload-artifact。GitHub返回Actions产物存储配额已满；原始状态及日志保存在 `editorial/pending-010/ci-010ac-terminal-failure.json`、`ci-010ac-artifact-quota.txt`。不能把整个运行写成成功，也不反复重跑已知配额失败的17分钟作业。

## 独立发现的本地构建问题

`sync-search.mjs`把生成索引复制到被Git忽略的public/pagefind以供开发预览。下一次Astro构建把这份旧索引复制回dist；Pagefind生成新索引时又留下旧散列文件。长期本地构建积累9,046个文件、246,917,236字节。干净CI检出没有这份被忽略的本地副本，因此这个问题不能用来解释此次远端配额失败的全部原因。

构建命令现在在生成Pagefind前调用 `scripts/prepare-pagefind.mjs`，只清理当次dist中的生成目录；拒绝指向别处的符号链接。三个Node回归检查验证连续构建清理、正文保留和链接边界；CI新增同一检查，没有删除或降级任何测试，也没有绕过产物失败步骤。

一次干净重建后，Pagefind目录为1,193文件、13,151,301字节。1,518个非Pagefind产物逐字节不变，1,000个当前文章搜索fragment与清理前归档逐字节相同。初次额外要求metadata散列相同的断言失败；没有把这个未满足条件写成通过，也没有据此声称词条丢失。后续分别比较实际文章fragment及完整页面/搜索行为。前后诊断、原归档SHA与逐项比对见 `editorial/corrections/010ac-search-output/`。

原本地静态包保留在 `.cache/static-deliveries/ai-wiki-892cf6c-preview.tar.gz`。干净包在 `.cache/static-deliveries/ai-wiki-500-topics-clean-preview.tar.gz`，约37MB。干净包仍是500主题/1,000正文的预览版；第11批草稿不进入网站。源码可以重新构建该站点，归档及其校验和另做私有交付；没有公开部署或修改仓库可见性。

完整的当前检查记录见 `editorial/corrections/010ac-search-output/validation.json`。旧892cf6c整体CI失败仍保留原状态；工作分支的新构建修正由本地记录证明，不借用旧CI冒充本提交远端成功。
