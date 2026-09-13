"""One-time correction: preserve initial drafts, align six anchors and add reading routes."""
from pathlib import Path
import json
import hashlib

R = Path(__file__).resolve().parents[1]
P = R/'editorial/pending-012'
D = P/'drafts-012b'
ARCHIVE = P/'draft-revisions-012b/anchor-contract'
RESEARCH = {
    'vqvae': {
        'en': 'Read the VQ-VAE paper in order: nearest-code representation in Section 3.1, gradient routes in 3.2, then the learned prior in 3.3. First submitted in 2017, the inspected v2 is dated 2018-05-30. Compare its three loss roles with the fixed Sonnet quantizer, then trace the positive reconstruction error in the same repository’s example notebook. The code explains an implementation choice; the paper explains the model and the scope of its original experiments. Neither source makes our seven-parameter example an image-model reproduction.',
        'zh': '阅读VQ-VAE论文时，按3.1节最近码表示、3.2节梯度流向、3.3节学习先验的顺序。论文首投于2017年，所读v2为2018-05-30。将三种损失职责与固定Sonnet量化器对照，再查看同仓库示例notebook中的正重建误差。代码说明一种实现选择，论文说明模型及原实验范围；二者都不能把本篇七参数例子变成图像模型复现。'},
    'gans': {
        'en': 'The original 2014 paper is most useful when read as three separate arguments: Section 3 defines the learning procedure, Section 4.1 identifies an ideal optimum, and Section 4.2 lists conditions for a convergence argument. The 2018 convergence paper examines what can fail outside such conditions. Read its Dirac-GAN example before treating an equilibrium theorem as a prediction about a finite training trace. Our quadrature example illustrates one successful restricted run; it does not establish the missing general guarantee.',
        'zh': '读2014年原论文时，把三段论证分开：第3节定义学习过程，4.1节确定理想最优解，4.2节列出收敛论证条件。2018年收敛论文分析超出条件后可能出现什么失败。先读Dirac-GAN例子，再判断能否把均衡定理用来预测有限训练轨迹。本篇求积例只展示一次受限设置中的成功运行，不能补上一般保证。'},
    'gan-training': {
        'en': 'Use Section 3 of the 2014 GAN paper for the non-saturating objective and its Section 6 for the many-noise-values-to-one-output failure. Then read Sections 2.2 and 3.3 of the 2018 convergence paper for rotation and zero-centered regularization. These source locations answer different questions. Its general-network results have additional hypotheses; this article only checks the explicit finite game and finite-mode calculations, rather than claiming to reproduce those full proofs or image experiments.',
        'zh': '用2014年GAN论文第3节核对非饱和目标，第6节核对多个噪声值映射同一输出的失败；再读2018年收敛论文2.2、3.3节的旋转与零中心正则化。不同段落回答不同问题。一般网络结论还带有额外假设；本篇只检查明确写出的有限博弈与有限模式计算，不冒称复现了完整证明或图像实验。'},
    'wgan': {
        'en': 'Both WGAN and WGAN-GP first appeared in 2017, but the inspected files are WGAN v3 dated December 6 and WGAN-GP v1 dated March 31. Compare WGAN Sections 2–3 with WGAN-GP Algorithm 1 and Section 4. Keep the version, sign convention, optimizer and clipping or penalty settings beside any reported loss. The fixed author implementations provide concrete comparisons, including a toy penalty weight different from the paper default; no upstream training is represented here as having been rerun.',
        'zh': 'WGAN与WGAN-GP都首发于2017年，但这里所读文件分别是12月6日的WGAN v3和3月31日的WGAN-GP v1。比较WGAN第2—3节与WGAN-GP算法1、第4节；解释损失时同时写清版本、符号约定、优化器、裁切或惩罚配置。固定作者实现提供具体对照，包括与论文默认值不同的toy惩罚权重；本篇没有声称重新运行过上游训练。'},
}


def main():
    assert not ARCHIVE.exists(), 'Do not rerun or overwrite corrected drafts'
    files = sorted(list(D.glob('*/*.body'))+list(D.glob('*/*.mdx')))
    assert len(files) == 16
    ARCHIVE.mkdir(parents=True)
    hashes = {}
    for f in files:
        original = f.read_text()
        target = ARCHIVE/f.relative_to(D)
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(f.read_bytes())
        hashes[str(f.relative_to(R))] = hashlib.sha256(f.read_bytes()).hexdigest()
        assert original.count('<h2 id="definition">') == original.count('<h2 id="derivation">') == 1
        text = original.replace('<h2 id="definition">', '<h2 id="theory">')
        text = text.replace('<h2 id="derivation">', '<h3 id="derivation">')
        # Change only the closing tag for that exact subheading, preserving all prose/equations/code.
        start = text.index('<h3 id="derivation">'); end = text.index('</h2>', start)
        text = text[:end]+'</h3>'+text[end+5:]
        lang = f.stem
        title = 'Reading the papers as separate claims' if lang == 'en' else '沿着不同问题读论文'
        marker = '\n['
        # All reference definitions are at the end, after the exercise answers.
        start = text.rfind('\n\n[')
        while start > 0 and text[text.rfind('\n', 0, start-1)+1:start].startswith('['):
            break
        import re
        match = re.search(r'^\[[^\]]+\]: https://', text, re.M)
        assert match
        text = text[:match.start()]+f'<h2 id="research">{title}</h2>\n\n'+RESEARCH[f.parent.name][lang]+'\n\n'+text[match.start():]
        f.write_text(text)
    (ARCHIVE/'hashes.json').write_text(json.dumps(hashes, indent=2)+'\n')
    (ARCHIVE/'README.md').write_text('2026-09-13：初稿主锚点误用definition/derivation且缺research。保留原8篇和8份body；改为theory主节与derivation子节，补双语论文阅读路线。公式、代码、例子和答案未改。非出版阶段纠错；compose-vqgan-drafts.py禁止重跑覆盖。\n')
    print('Eight drafts aligned with six stable anchors; original bytes preserved.')


if __name__ == '__main__':
    main()
