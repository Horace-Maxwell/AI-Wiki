# 整数边界修正

2026-09-13。首轮32项通过后追加两个整数极值条件，32项中的2项失败，原代码/输出/测试/validator及失败日志均保留。MIR的uint64音高60减69发生无符号回绕，造成频率溢出；转float后再减法。生成模型abs(int64最小值)仍为负，绕过±8检查；改为上下界直接比较。两修正不改变普通输入算法或演示结果。最终tests-checkpoint-reviewed与checkpoint-011n-prototypes-reviewed重新执行和绑定真实新输入，旧checkpoint只证明旧阶段，不能沿用其SHA。
