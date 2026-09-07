import numpy as np

def normalise(values):
    scale=max(float(np.max(np.abs(values),initial=0)),1e-12)
    scaled=values/scale
    return scaled/np.sqrt(np.dot(scaled,scaled)+(1e-12/scale)**2)

def l2_hys(values):
    return normalise(np.minimum(normalise(values),.2))

def hog(image):
    a=np.asarray(image,dtype=float)
    if a.ndim!=2 or min(a.shape,default=0)<16 or any(n%8 for n in a.shape) or not np.isfinite(a).all():
        raise ValueError('finite grayscale dimensions must be multiples of 8 and at least 16')
    p=np.pad(a,1,mode='edge')
    gx=p[1:-1,2:]-p[1:-1,:-2];gy=p[2:,1:-1]-p[:-2,1:-1]
    magnitude=np.hypot(gx,gy)
    angle=np.mod(np.arctan2(gy,gx),np.pi)*9/np.pi
    blocks=[]
    for top in range(0,a.shape[0]-15,8):
        for left in range(0,a.shape[1]-15,8):
            hist=np.zeros((2,2,9))
            for y in range(16):
                for x in range(16):
                    cy,cx=(y+.5)/8-.5,(x+.5)/8-.5
                    by,bx=int(np.floor(cy)),int(np.floor(cx))
                    o=angle[top+y,left+x];bo=int(np.floor(o));fo=o-bo
                    fy,fx=cy-by,cx-bx
                    weight=magnitude[top+y,left+x]*np.exp(-((x-7.5)**2+(y-7.5)**2)/(2*8**2))
                    for iy,wy in ((by,1-fy),(by+1,fy)):
                        for ix,wx in ((bx,1-fx),(bx+1,fx)):
                            if 0<=iy<2 and 0<=ix<2:
                                hist[iy,ix,bo%9] += weight*wy*wx*(1-fo)
                                hist[iy,ix,(bo+1)%9] += weight*wy*wx*fo
            blocks.append(l2_hys(hist.ravel()))
    return np.concatenate(blocks)

if __name__=='__main__':
    ramp=np.tile(np.arange(16,dtype=float),(16,1))
    print('one block dimensions:',hog(ramp).size)
    print('64x128 window dimensions:',hog(np.zeros((128,64))).size)
    print('contrast reversal:',np.allclose(hog(ramp),hog(20-ramp)))
    print('constant window norm:',np.linalg.norm(hog(np.ones((16,16)))))
