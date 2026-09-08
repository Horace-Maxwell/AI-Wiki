# 目标跟踪计算图英文页脚裁切修正

在最终文章的390像素视口截图中，英文手机SVG的页脚超出图边界。原文为“Computed synthetic examples, not benchmark scores.”，改为“Synthetic examples; not benchmark scores.”。桌面英文版本同步使用同一句；中文图、正文、公式和程序未改。

`manifest.json`保存修正前两张英文SVG及生成器的路径和SHA，三份归档逐字等同基线9f1be1defb8cc09d569e27ca0bffc639ca8bb78f。`review-before.json`保留更新依赖之前的正式审校记录；六份冻结正文/元数据/程序/输出/测试原件不改。

重新生成时，data.json的六个循环核响应末位产生约1e−17量级浮点变化；保护断言阻止了直接更新依赖。已保存再生成值到regenerated-data-roundoff.json，逐字段验证相对/绝对1e−14以内一致后保留原data.json字节与SHA。没有用刷新哈希掩盖数据差异。后续重新运行生成器仍需检查意外变化。

仅两个英文SVG的正式依赖SHA更新。浏览器测试增加实际SVG文本getBBox边界断言，涵盖两语言、390/768/1536视口；最终执行结果记录在本批出版说明和QA，不能把此文件本身当成测试通过证据。
