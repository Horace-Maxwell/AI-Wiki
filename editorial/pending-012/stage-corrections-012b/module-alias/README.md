# 正式测试模块别名冲突

2026-09-13，首次隔离候选116项中2项测试报UnboundLocalError。原型测试把临时矩阵命名m；转成正式MDX模块别名m后产生m=m.update_matrix，局部变量遮蔽了模块。不是模型、公式或梯度错误。

将两个测试的局部矩阵变量明确改为matrix，同步修正准备器的转换规则；未修改断言、容差、正文、程序或数字快照。原正式测试、准备器、验证器、失败日志及SHA在此保留。旧临时候选/private/tmp/aiwiki-012b-formal-candidate不覆盖；修正版使用独立目录后缀-reviewed。后续验证日志使用stage-012b-reviewed-N.txt，原stage-012b-0.txt保留。
