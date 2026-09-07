import numpy as np

MIX=np.array([[1.,.3,.2],[.4,1,.1],[.2,.5,1.]])


def render(code):
    code=np.asarray(code,dtype=float);brightness=np.exp(code[...,0]);cosine=code[...,1];sine=code[...,2];return brightness[...,None]*np.stack([1+.5*cosine,1+.5*sine,1-.5*cosine,1-.5*sine],axis=-1)


def encode(image):
    image=np.asarray(image,dtype=float);brightness=image.mean(axis=-1)
    if image.shape[-1]!=4 or np.any(brightness<=0) or not np.isfinite(image).all():raise ValueError('Use finite four-pixel observations with positive mean brightness.')
    return np.stack([np.log(brightness),(image[...,0]-image[...,2])/brightness,(image[...,1]-image[...,3])/brightness],axis=-1)


def code(log_brightness,angle):return np.array([log_brightness,np.cos(angle),np.sin(angle)])


def jacobian(angle):return np.array([[1.,0],[0,-np.sin(angle)],[0,np.cos(angle)]])


def calibration():
    targets=np.array([code(0.,0.),code(0.,np.pi/2),code(np.log(2),np.pi),code(-np.log(2),3*np.pi/2)]);mixed=targets@MIX;unmix=np.linalg.lstsq(mixed,targets,rcond=None)[0];return unmix


if __name__=='__main__':
    c=code(np.log(1.5),.6);image=render(c);ideal=encode(image);mixed=ideal@MIX;reconstruction=render(mixed@np.linalg.inv(MIX));print('ideal / mixed code',ideal.round(9).tolist(),mixed.round(9).tolist(),'reconstruction error',float(np.max(np.abs(reconstruction-image))))
    ji=jacobian(.6);jm=MIX.T@ji;print('ideal intervention Jacobian',ji.round(6).tolist(),'mixed Jacobian',jm.round(6).tolist());print('wrong-block derivative energy',round(float(np.sum(ji[1:,0]**2)+ji[0,1]**2),9),round(float(np.sum(jm[1:,0]**2)+jm[0,1]**2),9))
    unmix=calibration();test=np.array([code(b,a) for b in (-.3,.4) for a in np.linspace(0,2*np.pi,7)]);print('supervised unmix held-out error',float(np.max(np.abs((test@MIX)@unmix-test))))
