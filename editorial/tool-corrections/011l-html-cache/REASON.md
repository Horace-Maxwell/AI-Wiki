# 011l网页缓存修正

实际Oxford页面无HTTP charset，但meta声明iso-8859-1，旧工具强制UTF-8失败。WaveNet公告的裸alt属性解析为None，旧工具join失败。失败报告保留pending-011/page-downloads-011l.json，原工具在此保存。新增严格HTTP/meta/BOM默认编码识别，记录编码来源与响应字节散列；空alt按空串处理。已缓存UTF-8 HTML继续读取，原件与旧报告不覆盖。只修研究工具，无正文/模型/图或生产数据变更。
