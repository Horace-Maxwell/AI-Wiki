"""Render original masks and measured identity failure from the formal article."""
from pathlib import Path
from html import escape
import json
import re

root = Path(__file__).resolve().parents[1]
api = {'__name__': 'article_figure'}
text = (root/'src/content/articles/en/instance-segmentation.mdx').read_text()
exec(re.search(r'```python\n(.*?)\n```', text, re.S)[1], api)
np = api['np']
truth = np.zeros((2, 10, 12), bool)
truth[0, 2:6, 2:5] = 1
truth[1, 2:6, 6:9] = 1
image = np.where(truth.any(axis=0), .9, .1)
separate, _, labels = api['baseline'](image)
image[3, 5] = .9
merged, _, merged_labels = api['baseline'](image)
result = api['demo']()
assert result['bridgedForegroundIoU'] == .96
assert result['bridgedPairwiseIoU'] == [[.48, .48]]
assert result['separateAP50_101'] == 1 and result['bridgedAP50_101'] == 0
data = {'truthMasks': truth.astype(int).tolist(), 'separateLabels': labels.tolist(),
        'mergedLabels': merged_labels.tolist(), 'bridgePixelYX': [3, 5], 'result': result}
out = root/'public/examples/vision/instance-segmentation'
out.mkdir(parents=True, exist_ok=True)
(out/'data.json').write_text(json.dumps(data, indent=2)+'\n')
truth_labels = truth[0].astype(int)+2*truth[1]
for lang in ['en', 'zh']:
    titles = ['Two annotated objects', 'Separate components', 'One bridge joins them'] if lang == 'en' else ['两个真值物体', '两个独立分量', '一个像素连成一体']
    details = [['12 pixels per object', 'Identity is preserved'], ['Two predictions', 'Single-image AP50 = 1'], ['Foreground IoU = 0.96', 'Each instance IoU = 0.48', 'Single-image AP50 = 0']] if lang == 'en' else [['每个物体12像素', '保留独立身份'], ['两个预测', '单图AP50 = 1'], ['前景IoU = 0.96', '每个实例IoU = 0.48', '单图AP50 = 0']]
    for mobile in [False, True]:
        width, height = (320, 980) if mobile else (900, 420)
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc" lang="{lang}">',
                 f'<title id="title">{escape("One pixel changes instance identity" if lang == "en" else "一个像素改变实例身份")}</title>',
                 f'<desc id="desc">{escape("Measured synthetic example: a bridge merges two components without much change in foreground overlap." if lang == "en" else "实际计算的合成例子：一个桥接点合并两个分量，前景重叠却变化很小。")}</desc>',
                 f'<rect width="{width}" height="{height}" rx="14" fill="#f7f9ff"/>',
                 '<g font-family="system-ui,sans-serif" fill="#172033">']
        def line(x, y, value, size=16, bold=False):
            parts.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="middle" font-weight="{650 if bold else 400}">{escape(value)}</text>')
        heading = ('One pixel, two identities' if mobile else 'Instance identity, one pixel at a time') if lang == 'en' else '逐像素检查物体身份'
        line(width/2, 34, heading, 20, True)
        for i, grid in enumerate([truth_labels, labels, merged_labels]):
            x = 52 if mobile else 42+300*i
            y = 100+280*i if mobile else 96
            line(x+108, y-20, titles[i], 18 if mobile else 17, True)
            for row in range(10):
                for col in range(12):
                    value = grid[row, col]
                    color = ['#ffffff', '#2f63e8', '#ce7026'][int(value)]
                    stroke = '#10223e' if i == 2 and (row, col) == (3, 5) else '#dce3f0'
                    sw = 2 if i == 2 and (row, col) == (3, 5) else .6
                    parts.append(f'<rect x="{x+18*col}" y="{y+18*row}" width="18" height="18" fill="{color}" stroke="{stroke}" stroke-width="{sw}"/>')
            for j, detail in enumerate(details[i]):
                line(x+108, y+207+22*j, detail, 19 if mobile else 15, j == len(details[i])-1)
        if mobile:
            line(width/2, height-38, 'Ordinary instances · one image' if lang == 'en' else '普通实例 · 单张图像', 14)
            line(width/2, height-18, 'IoU threshold 0.5' if lang == 'en' else 'IoU阈值0.5', 14)
        else:
            line(width/2, height-18, 'Ordinary instances · one image · IoU threshold 0.5' if lang == 'en' else '普通实例 · 单张图像 · IoU阈值0.5', 13)
        parts.extend(['</g>', '</svg>'])
        (out/f'{lang}{"-mobile" if mobile else ""}.svg').write_text('\n'.join(parts)+'\n')
print('Rendered four bilingual responsive diagrams from formal instance code.')
