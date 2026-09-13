实际手机页面审阅发现(z-a)^2中的指数与底数断行。运行树：根KaTeX0.18.5提供CSS，rehype-katex7.0.1实际用KaTeX0.16.47生成HTML。HTML含.base，0.18.5样式已使用.katex-base；浏览器中.base变为inline/white-space:normal，指数落到下一行。保存原依赖、原截图与旧成功E2E日志；旧测试只查显示公式数量/无错误标记，没有验证行内排版。修复方向是将根CSS包精确锁到现有渲染器0.16.47并增加版本/实际排版检查，不用局部CSS掩盖版本错配，不修改既有正文和冻结稿。

离线安装因npm registry元数据未缓存（ENOTCACHED）未成功；随后经授权联网执行npm install --ignore-scripts --no-audit --no-fund --save-exact katex@0.16.47，移除4个冗余包、改变2个包，未执行安装脚本。根依赖与锁文件保留精确版本；check命令加入实际renderer/CSS一致性回归。
