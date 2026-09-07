"""Original arithmetic fixtures for pending segmentation chapters; not a detector."""
import json
import math


def metrics(hist):
    """Rows are truth, columns prediction; omit only classes with zero IoU union."""
    classes=len(hist)
    total=sum(map(sum,hist))
    if total == 0:
        return {'accuracy':None,'class_iou':[None]*classes,'mean_iou':None}
    ious=[]
    for c in range(classes):
        union=sum(hist[c])+sum(row[c] for row in hist)-hist[c][c]
        ious.append(hist[c][c]/union if union else None)
    valid=[x for x in ious if x is not None]
    return {'accuracy':sum(hist[c][c] for c in range(classes))/total,
            'class_iou':ious,'mean_iou':sum(valid)/len(valid)}


def unet_sizes(side=572):
    """Four valid-convolution down/up levels; assert even sizes before pooling."""
    down=[]
    for _ in range(4):
        side-=4
        if side <= 0 or side % 2:
            raise ValueError('positive even feature width needed before each pool')
        down.append(side)
        side//=2
    side-=4
    if side <= 0:raise ValueError('input too small for valid convolutions')
    bottleneck=side
    up=[]
    for skip in reversed(down):
        side*=2
        if skip < side or (skip-side) % 2:
            raise ValueError('skip cannot be symmetrically cropped')
        up.append({'upsampled':side,'skip':skip,'crop_each_side':(skip-side)//2,'output':side-4})
        side-=4
    return {'down':down,'bottleneck':bottleneck,'up':up,'output':side}


if __name__ == '__main__':
    imbalance=metrics([[99,0],[1,0]])
    assert imbalance['accuracy']==.99 and imbalance['mean_iou']==.495
    image_a=[[50,0],[0,50]];image_b=[[0,0],[2,0]]
    per_image=(metrics(image_a)['mean_iou']+metrics(image_b)['mean_iou'])/2
    pooled=metrics([[50,0],[2,50]])['mean_iou']
    assert per_image==.5 and math.isclose(pooled,25/26)
    absent_both=metrics([[2,0,0],[0,2,0],[0,0,0]])
    false_positive=metrics([[2,0,1],[0,2,0],[0,0,0]])
    assert absent_both['class_iou'][2] is None and false_positive['class_iou'][2]==0
    assert metrics([[0,0],[0,0]])['mean_iou'] is None
    geometry=unet_sizes()
    assert geometry['down']==[568,280,136,64] and geometry['bottleneck']==28
    assert [s['crop_each_side'] for s in geometry['up']]==[4,16,40,88]
    assert geometry['output']==388
    assert math.log(.2)<math.log(.8) and -math.log(.8)<-math.log(.2)
    print(json.dumps({'all_background_prediction':imbalance,'mean_image_iou':per_image,
                     'pooled_dataset_iou':pooled,'absent_both':absent_both,
                     'absent_truth_with_false_positive':false_positive,'original_unet_sizes':geometry,
                     'printed_positive_log_values':[math.log(.2),math.log(.8)],
                     'minimized_negative_log_values':[-math.log(.2),-math.log(.8)]},indent=2))
