# 012j：图文与候选检查

八篇正文只插入八个可逆figure块，移除后逐字恢复`checkpoint-012j-drafts.json`绑定的已审稿。正文、程序、来源、练习均未改写。43实际MDX检查、10独立数值/几何检查通过，`checkpoint-012j-integrated.json`合计53项。

四题共16SVG与4份data.json均从实际双语MDX执行生成。检查符号95→36、aaa重叠2/1、真实SentencePiece三词表28/29/48及词元2/5/2、Unigram精确后验/期望字符长度、缩放log2横轴/留出范围/构造+.3及RMSE。图中SPACE是普通空格的显示标签，不是程序输入字符。

24浏览器组合（四题×双语×390/768/1536）通过，四种字体边界无裁切；实际查看8张中文390/英文1536独立图。没有初图失败或修订。使用健康的原4323预览，PID21614及cwd正确；沙箱内curl不可达，正常授权的本地浏览器/HTTP检查成功，不是服务器故障。Python SWIG绑定在解释器退出有DeprecationWarning，测试通过，未隐藏警告。

正式61候选检查=27独立算法+24出版约束+10图检查。隔离stage验证静态对象键、正式MDX程序、生产schema、公式编译、literal正文、别名和全内容，七类命令均通过后冻结24payload。8新Source对象、四题三学习目标和quiz按候选精确登记。没有冻结后正文改动。

最终页面检查另发现行内代码的连续空格被CSS折叠；这是显示问题，不是原文或程序丢字。纠错目录`editorial/corrections/012j-inline-code-whitespace`保留旧CSS、旧E2E和原截图；新增一条`white-space: break-spaces`并验证两个空格实际占据约两倍宽度。完整最终报告另见publication-validation-012j.json；修正前build/types/e2e/links仍保留历史作用，不冒充最终页面证据。
