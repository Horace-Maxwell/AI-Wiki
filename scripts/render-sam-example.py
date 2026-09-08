"""Render the original reduced decoder's measured tensor path from formal MDX."""
from pathlib import Path
from html import escape
import json
import re

root = Path(__file__).resolve().parents[1]
api = {'__name__': 'sam_diagram'}
exec(re.search(r'```python\n(.*?)\n```', (root/'src/content/articles/en/segment-anything.mdx').read_text(), re.S)[1], api)
result = api['demo']()
assert result['embeddingShape'] == [2, 3, 32] and result['sparseShape'] == [2, 32]
assert result['trace'] == [{'tokens': [7, 32], 'imageSequence': [6, 32]}]*2
assert result['allMaskShape'] == [4, 8, 12] and result['upscaledShape'] == [8, 12, 4]
data = {'result': result, 'outputTokenCount': 5, 'qualityTokenCount': 1,
        'internalMaskTokens': 4, 'singleIndices': [0], 'multiIndices': [1, 2, 3],
        'weights': 'random', 'imageEncoderImplemented': False}
out = root/'public/examples/vision/segment-anything'
out.mkdir(parents=True, exist_ok=True)
(out/'data.json').write_text(json.dumps(data, indent=2)+'\n')
for lang in ['en', 'zh']:
    labels = (['Supplied image embedding', 'Point + placeholder', 'Learned output tokens',
               'Two two-way blocks', 'Upscaled image features', 'Four dynamic mask vectors',
               'Quality head', 'Four mask logit grids', 'Explicit output selection'] if lang == 'en'
              else ['给定图像嵌入', '点 + 占位', '可学习输出token', '两个双向注意力块',
                    '上采样图像特征', '四个动态掩码向量', '质量头', '四张掩码logit网格', '显式选择输出'])
    for mobile in [False, True]:
        width, height = (320, 1360) if mobile else (900, 560)
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc" lang="{lang}">',
                 f'<title id="title">{escape("SAM prompt-to-mask computation" if lang == "en" else "SAM提示到掩码计算")}</title>',
                 f'<desc id="desc">{escape("Measured reduced forward with supplied features and random weights; not pretrained segmentation." if lang == "en" else "给定特征与随机参数下实际运行的小前向；不是预训练分割结果。")}</desc>',
                 '<defs><marker id="arrow" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 Z" fill="#245aff"/></marker></defs>',
                 f'<rect width="{width}" height="{height}" rx="14" fill="#f7f9ff"/>',
                 '<g font-family="system-ui,sans-serif" fill="#172033">']
        def text(x, y, value, size=17, bold=False):
            parts.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="middle" font-weight="{650 if bold else 400}">{escape(value)}</text>')
        def arrow(d):
            parts.append(f'<path d="{d}" fill="none" stroke="#245aff" stroke-width="2" marker-end="url(#arrow)"/>')
        def box(i, x, y, w, h, lines):
            parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="white" stroke="#cbd7eb"/>')
            text(x+w/2, y+25, labels[i], 18 if mobile else 16, True)
            for j, line in enumerate(lines):
                text(x+w/2, y+51+j*23, line, 18 if mobile else 17)
        text(width/2, 32, 'A prompt changes the decoder' if lang == 'en' else '提示改变解码过程', 19 if mobile else 22, True)
        if mobile:
            text(160, 57, 'Inputs are separate' if lang == 'en' else '三类输入分别进入解码器', 14)
            for i, y, lines in [(0, 80, ['2×3×32']), (1, 185, ['2×32']), (2, 290, ['1 + 4 = 5 tokens' if lang == 'en' else '1 + 4 = 5个token'])]:
                box(i, 24, y, 272, 78, lines)
                arrow(f'M296,{y+39} H308 V411 H160 V436')
            box(3, 24, 440, 272, 125, ['7×32 tokens · 6×32 image' if lang == 'en' else '7×32 token · 6×32 图像', 'Final token → image' if lang == 'en' else '末次token → 图像注意力'])
            arrow('M160,565 V596')
            arrow('M296,491 H307 V739 H299')
            arrow('M296,537 H315 V989 H299')
            box(4, 24, 600, 272, 78, ['8×12×4'])
            box(5, 24, 700, 272, 78, ['4×4'])
            text(160, 802, 'Pointwise dot products' if lang == 'en' else '逐位置点积', 17)
            arrow('M24,639 H16 V827 H160 V844')
            arrow('M160,778 V791 M160,811 V844')
            box(7, 24, 848, 272, 78, ['4×8×12'])
            arrow('M24,887 H8 V1044 H160 V1056')
            box(6, 24, 950, 272, 78, ['4 scores (separate head)' if lang == 'en' else '4个分数（独立预测头）'])
            arrow('M160,1028 V1056')
            box(8, 24, 1060, 272, 125, ['Single: [0]' if lang == 'en' else '单掩码：[0]', 'Multi: [1, 2, 3]' if lang == 'en' else '多掩码：[1, 2, 3]', 'Not argmax' if lang == 'en' else '不是取最高分'])
            text(160, 1230, 'Random weights · supplied features' if lang == 'en' else '随机参数 · 给定特征', 15)
            text(160, 1257, 'No image encoder or training' if lang == 'en' else '没有图像编码器或训练', 15)
            text(160, 1300, 'Shapes measured by the program' if lang == 'en' else '尺寸来自实际程序', 15)
        else:
            for i, x, lines in [(0, 28, ['2×3×32']), (1, 328, ['2×32']), (2, 628, ['1 quality + 4 mask' if lang == 'en' else '1个质量 + 4个mask'])]:
                box(i, x, 72, 244, 78, lines)
                arrow(f'M{x+122},150 V184 H450 V206')
            box(3, 200, 210, 500, 86, ['7×32 tokens · 6×32 image' if lang == 'en' else '7×32 token · 6×32 图像', 'Then final token → image attention' if lang == 'en' else '随后执行末次token → 图像注意力'])
            for i, x, lines in [(4, 28, ['8×12×4']), (5, 328, ['4×4']), (6, 628, ['4 scores' if lang == 'en' else '4个分数'])]:
                arrow(f'M450,296 V322 H{x+122} V346')
                box(i, x, 350, 244, 78, lines)
            arrow('M150,428 V444 H330 V458 M450,428 V444 H330 V458')
            box(7, 180, 462, 300, 70, ['4×8×12'])
            arrow('M480,497 H596 M750,428 V458')
            box(8, 600, 462, 272, 70, ['[0]  /  [1, 2, 3]'])
        parts.extend(['</g>', '</svg>'])
        (out/f'{lang}{"-mobile" if mobile else ""}.svg').write_text('\n'.join(parts)+'\n')
print('SAM tensor diagram: four localized SVGs and measured data.')
