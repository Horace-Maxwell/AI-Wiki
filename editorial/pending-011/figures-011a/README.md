# 011a 计算图与限定验收

六题各有中英桌面/手机版，共24张SVG。`scripts/render-language-task-examples.py`执行真实双语MDX，复用本仓库Canvas；不执行上游代码。默认输入草稿，`--production`必须读取正式正文。已存在的数值JSON不同则拒绝覆盖；重绘须重新验证。

`validation.json`绑定最终插图稿、程序SHA、渲染器及资产；`browser.json`的36组独立picture页面覆盖两语言、390/768/1536宽度和四备用字体。十一项数值/编码检查见`tests.txt`。实际查看并保存本目录六张PNG；完整文章E2E另见出版记录，独立图测试不能代替全文验收。

图解选择：SRL联合约束与三候选边缘，共指六种森林与分组概率，IE限定语及拒绝，关系方向与OTHER分母，方面情感及否定/讽刺错误，文本分类拒答覆盖率。图注都说明合成条件；条形图标尺、损失轨迹与所有显示数值由程序生成或已核手算提供。

先前正文在`figure-insertion-011a.patch/json`完整保全；仅插图块增加，移除块可逐字恢复。旧all-six报告为插图前的历史记录，当前正文使用各题`validation-integrated.json`和本批`publication-input-011a.json`。没有刷新旧报告SHA冒充重跑。
