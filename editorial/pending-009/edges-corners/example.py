import numpy as np

def harris(image, k=.04):
    a=np.asarray(image,dtype=float)
    if a.ndim!=2 or min(a.shape,default=0)<3 or not np.isfinite(a).all():
        raise ValueError('need a finite grayscale image at least 3x3')
    if not np.isfinite(k) or not 0<k<.25:
        raise ValueError('k must lie between 0 and .25 for this example')
    padded=np.pad(a,1,mode='edge')
    gx=(padded[1:-1,2:]-padded[1:-1,:-2])/2
    gy=(padded[2:,1:-1]-padded[:-2,1:-1])/2
    def window_sum(values):
        p=np.pad(values,1,mode='edge'); out=np.zeros_like(values)
        for y in range(3):
            for x in range(3):
                out += p[y:y+a.shape[0],x:x+a.shape[1]]
        return out
    xx,yy,xy=window_sum(gx*gx),window_sum(gy*gy),window_sum(gx*gy)
    matrices=np.empty((*a.shape,2,2))
    matrices[:,:,0,0]=xx;matrices[:,:,1,1]=yy
    matrices[:,:,0,1]=xy;matrices[:,:,1,0]=xy
    response=xx*yy-xy*xy-k*(xx+yy)**2
    return response,matrices

if __name__=='__main__':
    flat=np.ones((5,5)); edge=np.zeros((5,5));edge[:,2:]=1
    corner=np.zeros((5,5));corner[2:,2:]=1
    for label,patch in [('flat',flat),('edge',edge),('corner',corner)]:
        response,m=harris(patch)
        print(label, 'R:',round(float(response[2,2]),4),'eigenvalues:',np.linalg.eigvalsh(m[2,2]).round(4).tolist())
