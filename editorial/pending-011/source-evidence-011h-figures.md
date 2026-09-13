# 011h计算图：独立验证，尚未插文

2026-09-13。五题20张SVG（每题中英各桌面/手机）与5份不可覆盖数值JSON在public/examples/audio/主题ID。数据由当前双语MDX的完整程序实际生成，保留programSHA256；不调用旧原型作回退。复用先前已检AudioFigure的有符号坐标和网格，另写render-speech-recognition-examples.py；不是下载论文图或AI图像生成。

图内容分别为ASR汇总排名/空参考/丢失否定；HMM状态后验、训练密度与几何时长；CTC多路径概率、条件后验和训练；RNN-T两类边后验、末blank及路径概率；Whisper给定Mel功率、时间几何及三个诊断边界。坐标含单位/索引，各bar标尺与热图色阶明确，不将训练曲线当语料识别成绩。

## 实际检查

11项图数据/几何检查覆盖当前MDX及渲染器绑定、20SVG身份/可访问说明、条宽/数值、曲线坐标/采样点、网格索引/颜色/透明度和五题已知结果。初次1项精确浮点断言(.15999999999999998==.16)失败，旧断言在figure-revisions-011h/float-comparison；改14位小数比较，不改数据。最终11项通过。

沿用frontend-testing-debugging流程。Browser plugin及browser skill未提供，因此使用已安装Chrome/Playwright。复用127.0.0.1:4323/PID77224，已查监听和cwd；首次sandbox curl不能连接不代表服务故障，后续浏览器实际HTTP200。没有启动新服务或新增用户标签。

目标流程：从本地SVG构造独立picture/figure页 → 在390、768、1536宽度间切换 → currentSrc采用正确中英/手机资源，无空图、溢出、框架遮罩或相关console错误。五题×双语×三宽度共30项；四字体边框检测、页面title身份及HTTP检查通过。此流程只测图，不含正式文章、搜索、收藏或最终构建。

实际查看五张中文390截图、五张英文1536截图。ASR条形比例与数值清楚；HMM负log密度和后验分开；CTC零质量保留明确数字；RNN-T不同网格色阶明确且有末blank条件；Whisper静音−1.5、20ms与解码矩阵有说明。未发现截断或重叠。沿用现有浅底/蓝色/技术阅读视觉，不是整页与设计稿的重新验收。

Whisper视觉复核另补“reset仅在本次尝试被选中且片段保留时适用”的中英图注，避免将retry/reset两判断误读为同时执行。旧渲染器与4SVG在figure-revisions-011h/conditional-reset；数据JSON及正文未改。之后30项重新通过。初次checkpoint尝试比较两次截图字节，发现不一致而停止；没有假定其余图片相同，随后实际查看全部最终10张中英手机/桌面截图。旧记录器及说明保留screenshot-observation，未推断PNG差异成因。

最终证据figure-evidence-011h（30项report、20截图和11项计算日志），原Whisper两张截图及首报告也保留。checkpoint-011h-figures.json绑定当前文件及草稿checkpoint。单AI作者查看，不能称独立人工审校。

## 下一步

当前图尚未插入MDX；五题仍是草稿，不计出版。先写不可覆盖的插图器，保全基线稿和补丁，加入picture及对应说明，再查当前整合稿、真实生产路径候选；通过后冻结/登记并完成整站构建与双语页面流程。不能重跑已应用的011g或更早插图/出版器。正式仍528主题/1056正文。
