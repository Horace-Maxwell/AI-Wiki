import numpy as np

def normalise(values):
    scale=max(float(np.max(np.abs(values),initial=0)),1e-12)
    scaled=values/scale
    return scaled/np.sqrt(np.dot(scaled,scaled)+(1e-12/scale)**2)

def sift_descriptor(patch):
    # Input has already been resampled into a canonical scale/orientation frame.
    # Its one-pixel border supports derivatives on the central 16x16 region.
    a=np.asarray(patch,dtype=float)
    if a.shape!=(18,18) or not np.isfinite(a).all():
        raise ValueError('need a finite 18x18 canonical grayscale patch')
    gx=(a[1:-1,2:]-a[1:-1,:-2])/2
    gy=(a[2:,1:-1]-a[:-2,1:-1])/2
    magnitude=np.hypot(gx,gy)
    angle=np.mod(np.arctan2(gy,gx),2*np.pi)*8/(2*np.pi)
    hist=np.zeros((4,4,8))
    for y in range(16):
        for x in range(16):
            cy,cx=(y+.5)/4-.5,(x+.5)/4-.5
            by,bx,bo=int(np.floor(cy)),int(np.floor(cx)),int(np.floor(angle[y,x]))
            fy,fx,fo=cy-by,cx-bx,angle[y,x]-bo
            weight=magnitude[y,x]*np.exp(-((x-7.5)**2+(y-7.5)**2)/(2*8**2))
            for iy,wy in ((by,1-fy),(by+1,fy)):
                for ix,wx in ((bx,1-fx),(bx+1,fx)):
                    if 0<=iy<4 and 0<=ix<4:
                        hist[iy,ix,bo%8] += weight*wy*wx*(1-fo)
                        hist[iy,ix,(bo+1)%8] += weight*wy*wx*fo
    vector=normalise(hist.ravel())
    return normalise(np.minimum(vector,.2))

if __name__=='__main__':
    ramp=np.tile(np.arange(18,dtype=float),(18,1))
    descriptor=sift_descriptor(ramp)
    print('dimensions:',descriptor.size,'norm:',round(float(np.linalg.norm(descriptor)),6))
    print('positive gain and offset:',np.allclose(descriptor,sift_descriptor(3*ramp+7)))
    print('constant patch norm:',np.linalg.norm(sift_descriptor(np.ones((18,18)))))
    print('final clipping example:',normalise(np.minimum(normalise(np.array([1.,0.])),.2)).tolist())
