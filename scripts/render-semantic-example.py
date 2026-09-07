"""Render the authored semantic-segmentation experiment; never download visual assets."""
from pathlib import Path
import re,json
from html import escape

root=Path(__file__).resolve().parents[1]
article=root/'src/content/articles/en/semantic-segmentation.mdx'
api={'__name__':'figure_example'}
exec(re.search(r'```python\n(.*?)\n```',article.read_text(),re.S)[1],api)
np=api['np'];image,labels=api['scene'](11,3,3);test,truth=api['scene'](29,4,2);params=api['initialize']()
for _ in range(120):
    logits,cache=api['forward'](image,params)
    _,dz,_=api['pixel_loss'](logits,labels,[1,3]);gradient,_=api['backward'](cache,params,dz)
    for name in params:params[name]-=.15*gradient[name]
model=api['forward'](test,params)[0].argmax(-1);threshold=(test[...,0]>.5).astype(int)
out=root/'public/examples/vision/semantic-segmentation';out.mkdir(parents=True,exist_ok=True)
evidence={'imageShape':list(test.shape),'validPixels':int((truth!=255).sum()),'modelConfusion':api['confusion'](truth,model,2).tolist(),'thresholdConfusion':api['confusion'](truth,threshold,2).tolist(),'displayOnly':'Input grayscale clips to [0,1] for display; training inputs remain unmodified.'}
assert evidence['modelConfusion']==[[65,3],[1,11]]
assert evidence['thresholdConfusion']==[[66,2],[0,12]]
for lang in ['en','zh']:
    names=['Input','Labels','Network','Threshold'] if lang=='en' else ['输入图像','真实标签','网络预测','阈值预测']
    title='One held-out synthetic scene' if lang=='en' else '一张保留的合成测试图'
    desc='Blue: foreground. Gray in masks: ignored labels. Red border: error at a valid pixel.' if lang=='en' else '蓝色：前景；掩码灰色：忽略标签；红框：有效像素上的错误。'
    for mobile in [False,True]:
        columns=2 if mobile else 4;width=440 if mobile else 860;height=530 if mobile else 300
        parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc" lang="{lang}">',
               f'<title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc>',
               f'<rect width="{width}" height="{height}" rx="12" fill="#f7f9ff"/>',
               '<g font-family="system-ui, sans-serif" fill="#172033">',
               f'<text x="20" y="29" font-size="19" font-weight="650">{escape(title)}</text>']
        for panel,data in enumerate([test[...,0],truth,model,threshold]):
            x=20+(panel%columns)*210;y=73+(panel//columns)*225
            parts.append(f'<text x="{x}" y="{y-14}" font-size="18" font-weight="600">{names[panel]}</text>')
            for row in range(9):
                for col in range(10):
                    if panel==0:
                        value=int(round(float(np.clip(data[row,col],0,1))*255));color=f'rgb({value},{value},{value})'
                    elif truth[row,col]==255:color='#aeb9cf'
                    else:color='#2359ff' if data[row,col] else '#ffffff'
                    error=panel>=2 and truth[row,col]!=255 and data[row,col]!=truth[row,col]
                    stroke='#df303d' if error else '#d9e1f2';line='2.6' if error else '.6'
                    parts.append(f'<rect x="{x+18*col}" y="{y+18*row}" width="18" height="18" fill="{color}" stroke="{stroke}" stroke-width="{line}"/>')
        if mobile:
            parts += [f'<text x="20" y="492" font-size="16">{escape("Blue = foreground · Gray mask = ignored" if lang=="en" else "蓝色：前景 · 掩码灰色：忽略")}</text>',f'<text x="20" y="516" font-size="16">{escape("Red border = wrong valid pixel" if lang=="en" else "红框：有效像素上的错误")}</text>']
        else:parts.append(f'<text x="20" y="277" font-size="17">{escape(desc)}</text>')
        parts+=['</g></svg>']
        (out/f'{lang}{"-mobile" if mobile else ""}.svg').write_text('\n'.join(parts)+'\n')
(out/'data.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n')
print('Generated bilingual desktop/mobile figures from formal article; network4 errors, threshold2 errors.')
