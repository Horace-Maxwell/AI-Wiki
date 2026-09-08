# CRF 差分模型参数数：50 更正为 45

2026-09-08，基线 `301a9b14db6347d6e11ab3a5da483b05c7fac8f5`。

旧 `preflight-010ac/README.md` 写“全部 50 参数差分”。实际测试 `test_all_parameter_gradients_with_repeated_token_rows` 调用 `initialize([['x']])`，词表是 UNK 与 x，共两项。实际数组大小为 emission 10、transition 25、start 5、end 5，总计 **45**。`calculation.json` 记录本轮读取真实初始化数组的结果。

这是说明中的计数错误，不是遗漏了五个参数的测试。原测试遍历全部实际数组；程序、原测试和旧验证输出未变。改正当前 README 的这一处，保留 `original-preflight-README.md` 和精确 `parameter-count.patch`。新 NER 中英文正文明确区分 45 参数的差分模型与更大词表的训练演示，新增正文检查再次验证四组数组大小。

没有改写已冻结载荷、正式文章、生产计数或任何审校身份；未把本次改字称为重新运行旧的整组 86 项检查。当前直接 MDX 检查另有结果。
