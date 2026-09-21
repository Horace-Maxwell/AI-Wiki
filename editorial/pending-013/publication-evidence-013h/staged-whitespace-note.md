# 提交前空白检查

第一次全范围git diff --cached --check退出2，提交命令因此未执行。实际检查全部警告只来自四份原始工具日志的行尾空格/空行，以及保存的unified diff上下文空行；完整输出保留staged-whitespace-original.txt。没有正文、程序、元数据或规范文件的空白警告。

为保全已绑定SHA的原始日志与可逆补丁，未清洗这些证据。随后对其余全部暂存文件执行排除editorial/**/*.txt与editorial/**/*.patch的空白检查，退出0。这不是跳过正文或程序校验，也不改变已验收内容。
