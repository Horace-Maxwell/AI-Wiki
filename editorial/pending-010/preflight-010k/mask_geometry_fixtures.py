"""Original arithmetic fixtures, not an instance-segmentation model or COCO runner."""
import json
import numpy as np


def rle_counts(mask,order='F'):
    result=[];value=0;count=0
    for pixel in np.asarray(mask,dtype=np.uint8).ravel(order=order):
        if pixel==value:count+=1
        else:result.append(count);count=1;value=int(pixel)
    return result+[count]


def bilinear(feature,y,x,zero_far=True):
    h,w=feature.shape
    if zero_far and (y < -1 or y > h or x < -1 or x > w):return 0.
    y=np.clip(y,0,h-1);x=np.clip(x,0,w-1)
    y0,x0=int(y),int(x);y1,x1=min(y0+1,h-1),min(x0+1,w-1)
    dy,dx=y-y0,x-x0
    return float((1-dy)*(1-dx)*feature[y0,x0]+(1-dy)*dx*feature[y0,x1]+dy*(1-dx)*feature[y1,x0]+dy*dx*feature[y1,x1])


def align_average(feature,box,output=2,samples=2,aligned=False,zero_far=True):
    x0,y0,x1,y1=np.asarray(box,float)-(0.5 if aligned else 0.)
    width,height=x1-x0,y1-y0
    if not aligned:width,height=max(width,1.),max(height,1.)
    result=np.zeros((output,output))
    for row in range(output):
        for col in range(output):
            for iy in range(samples):
                for ix in range(samples):
                    y=y0+(row+(iy+.5)/samples)*height/output
                    x=x0+(col+(ix+.5)/samples)*width/output
                    result[row,col]+=bilinear(feature,y,x,zero_far)/(samples*samples)
    return result


if __name__=='__main__':
    diagonal=np.eye(2,dtype=bool);anti=~diagonal
    mask_iou=(diagonal&anti).sum()/(diagonal|anti).sum()
    assert mask_iou==0  # Both nonempty masks span the same full2x2 bounding box.
    crowd=np.ones((3,3),bool);detection=np.zeros_like(crowd);detection[1,1]=True
    regular=(crowd&detection).sum()/(crowd|detection).sum()
    crowd_overlap=(crowd&detection).sum()/detection.sum()
    assert regular==1/9 and crowd_overlap==1
    mask=np.array([[1,0,1],[0,1,0]],np.uint8)
    assert rle_counts(mask)==[0,1,2,2,1] and rle_counts(mask,'C')==[0,1,1,1,1,1,1]
    checker=(1+np.indices((3,4)).sum(axis=0))%2
    assert len(rle_counts(checker))==checker.size+1
    y,x=np.indices((5,5));plane=x+2*y
    legacy=align_average(plane,[1,1,3,3]);aligned=align_average(plane,[1,1,3,3],aligned=True)
    np.testing.assert_allclose(legacy,[[4.5,5.5],[6.5,7.5]])
    np.testing.assert_allclose(aligned,[[3,4],[5,6]])
    feature=np.full((2,2),7.);thin=[1.9,0,2.,1.]
    native_profile=align_average(feature,thin,output=1,zero_far=True)
    clamped_profile=align_average(feature,thin,output=1,zero_far=False)
    assert native_profile[0,0]==0 and clamped_profile[0,0]==7
    z=np.zeros((2,2,2));target=np.array([[1,0],[0,1]])
    def selected_bce(a):
        selected=a[0]
        return float(np.mean(np.maximum(selected,0)-selected*target+np.log1p(np.exp(-np.abs(selected)))))
    loss=selected_bce(z);z[1]=1000;assert selected_bce(z)==loss
    print(json.dumps({'same_box_mask_iou':float(mask_iou),'same_box_bbox_iou':1.,'crowd_example':{'ordinary_iou':float(regular),'crowd_overlap':float(crowd_overlap)},'uncompressed_rle':{'column_major':rle_counts(mask),'row_major':rle_counts(mask,'C'),'checker_pixels':int(checker.size),'checker_run_counts':len(rle_counts(checker))},'affine_plane_roi_align':{'legacy':legacy.tolist(),'aligned':aligned.tolist()},'thin_roi_source_derived_profiles':{'native_zero_far':native_profile.tolist(),'border_clamp_only':clamped_profile.tolist(),'upstreamExecuted':False},'selected_class_mask_bce':loss},indent=2))
