# 013b 六题图文联合检查

2026-09-20。十二篇完整双语稿、37公式对、24解释习题、六个程序、7去重Source（6新、1精确复用），现已接入24计算SVG。60实际MDX、12数值/几何、十二schema/MDX/literal/文案检查通过；72联合检查绑定checkpoint-013b-integrated.json，尚未形成正式出版候选或冻结。

36响应式图组合通过。每题中文390与英文1536共12张最终截图直接查看，检查预算/掩码、手写位置失败、MiB与淘汰差、查询头权重、分组转换误差和分块数值尺度。首屏文本、单位、颜色与轴一致，无边缘裁切。完整文章页仍待出版后检查；图工具的“通过”不是整页验收。

修订与失败均保留：

- 初次矩阵测试沿用全正矩阵假设，误要求零格也为蓝色。原渲染器对零格用不透明白色，更新为精确的零/非零颜色与透明度断言，其余几何条件不变；见figure-revisions-013b/zero-cell-test。
- 手机备用等宽字体检查发现三题四个英文标题过长，缩短标题，保留原程序、三题资产和全部失败浏览器结果；见mobile-titles。
- 视觉复核补中文“两端”行名、英文单数“KV group”，保留原图及程序；见labels。
- 试图按截图字节一致复用八张已查看图片时，guard拒绝。没有绕过视觉检查，直接查看全部八张最终图，加上四张已重看的图，总计12张最终图均实际查看。此前误命名为integrated的未插图检查文件保存在screenshot-reuse-guard目录，不作为联合证据。

每次改动后相关计算/浏览器检查重新运行。最终figure-tests-013b-final.txt为12测试；figure-evidence-013b/report.json为36组合。插图之后重新运行全部60正文检查及schema/编译/文案，再执行12图检查。十二figure块可逆恢复checkpoint-013b-drafts.json中审读稿。

下一步按六题共同出版：候选隔离目录复制渲染器完整依赖链（新增context-attention→training-data→pretraining→position-models→codecs-metrics→audio-foundations→language-task→structured-nlp），保留kv-cache engineering类型。应为main()打印JSON的程序调整旧demo()出版校验，不改正文程序接口来迁就旧生成器。源事实与技术自查不可写成独立人工审校。

当前生产603主题/1206正文、526Python+1Prolog、1423Sources没有变化；397主题与200实质导读及配套深化仍待完成。
