# 011b 主题模型图：渲染比对改用已存数据（2026-12-02）

- 现象：GitHub macos-15 runner（arm64，Python 3.12.10，NumPy 1.26.4）上，`test_renderer_and_accessible_dimensions` 用当场重算的数据重新渲染 SVG，与仓库中的 SVG 逐字节比较，有一个数值末位不同（`…922053` 对 `…9220546`）。本机 macOS 运行一致。6,617 项数值测试中只有这一项在 macOS runner 上失败。
- 原因：重算结果在不同机器的 Accelerate 实现上末位舍入不同；同一类中 `test_exact_current_bilingual_program_and_data` 已用容差比较重算数据与 `data.json`，并且通过。
- 修正：逐字节渲染比对改为从已提交的 `data.json` 渲染（本机验证 8 个 SVG 全部逐字节一致）。重算数据与 `data.json` 的容差比较、条形长度与标签的 13 位比较都不变。没有改动正文、数据、SVG 或审校记录。
- 影响：`editorial/pending-011/` 中 011b/011e 的历史验证记录绑定的是修改前测试文件的 SHA-256；这些记录保留原样，对应当时的输入。
