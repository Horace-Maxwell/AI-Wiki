# 015j原型检查与暂停交接

2026-09-24，单AI自查。仅function-calling原创标准库原型完成，不计正文或论文导读。实际运行输出在preflight-015j/function-calling-initial.json，12独立检查通过，日志同目录。

虚构BOOK库存5，第一次预订2后模拟响应丢失；同ID重试只返回既有收据，库存3、effect1。改参数复用ID被拒绝，相同参数换新ID是新操作，最终BOOK1/PEN8、effect2、ledger5。测试穷举64条长度3数量序列核库存守恒，全部六种结果乱序核ID关联；另核bool/浮点/负数等非法数量、重复JSON键、非JSON数值、权限、额外参数、未知SKU、收据不可变与重放前重新授权。

语法检查、调用权限、业务结果分别处理。手写契约只接受整数token，刻意比JSON Schema integer（允许1.0）更窄，不称通用schema实现。两步内存更新假定顺序且不中断；没有模型、网络、并发、持久事务、真实付款或预订，不能据此声称分布式恰好一次。deeply nested JSON等额外鲁棒性仍可在正文前复核，不冒称生产网关。

其余三个原型、八篇双语稿、正式来源登记、图形与出版验收尚未做。四题独立范围和已读来源见intake-015j.md/source-evidence-015j-partial.md；精确指纹见research-inputs-015j。上游原文件只在/tmp缓存，不执行也不作为授权材料复制进产品。
