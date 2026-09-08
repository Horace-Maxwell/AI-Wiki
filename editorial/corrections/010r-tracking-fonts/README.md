# 目标跟踪英文图的跨平台字体修正

2026-09-08 核实 CI 34184936259 在 a02807bfea45c187314096b45501b7c44c52ad71 上失败：110 项浏览器测试通过，目标跟踪图边界检查失败。英文手机图的第 3、4 个标题超出 viewBox。本地 system-ui 原先通过，改用 monospace 后准确重现同两项失败。

第 3 个英文标题改为“3. Keep the low-score box”，第 4 个改为“4. Circular shift direction”，桌面图同步。保留第三帧分数、编号序列和循环方向的具体计算；正文和中文标题不变。manifest.json 归档修正前两图、生成器与测试，review-before.json 保留原审校；上次页脚修正记录不变。

只替换生成器及英文 SVG 中这两个文字节点，没有执行生成器，没有改动 data.json、正文、程序、冻结稿或数值。实际核对更改后的文字含义及手机浏览器截图后，仅更新正式审校中两张英文图的 dependencies 指纹。其余图和数据指纹逐项不变。

四图 × 默认、sans-serif、serif、monospace 共 16 组浏览器边界检查通过，结果见 font-validation.json；完整手机 SVG 截图 /tmp/aiwiki-tracking-fonts-fixed.png 已实际查看。28 项正式计算/双语/图示测试通过。浏览器 E2E 保留原有界限并扩充字体覆盖，后续构建与 E2E 结果另记 QA；本文件不能预先代表未执行的最终 CI 成功。

首次类型检查将原始测试归档误当现行 TypeScript 编译，因归档位置的相对导入不成立产生四处错误。归档改用 .ts.txt 后缀，原字节和 SHA 保持不变；没有排除正式测试或放宽类型检查。
