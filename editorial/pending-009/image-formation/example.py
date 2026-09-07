import numpy as np

def intrinsics(values):
    k = np.asarray(values, dtype=float)
    if k.shape != (4,) or not np.isfinite(k).all() or min(k[:2]) <= 0:
        raise ValueError("need finite fx, fy > 0 and cx, cy")
    return k

def pose(rotation, translation):
    r, t = np.asarray(rotation, dtype=float), np.asarray(translation, dtype=float)
    if r.shape != (3,3) or t.shape != (3,) or not np.isfinite(r).all() or not np.isfinite(t).all():
        raise ValueError("need finite 3x3 rotation and length-3 translation")
    if not np.allclose(r.T @ r, np.eye(3), atol=1e-10, rtol=0) or not np.isclose(np.linalg.det(r), 1, atol=1e-10, rtol=0):
        raise ValueError("rotation must be orthonormal with determinant +1")
    return r, t

def project(points, calibration, rotation=np.eye(3), translation=np.zeros(3)):
    p = np.asarray(points, dtype=float)
    if p.ndim != 2 or p.shape[1] != 3 or not np.isfinite(p).all():
        raise ValueError("points must be a finite Nx3 array")
    fx, fy, cx, cy = intrinsics(calibration)
    r, t = pose(rotation, translation)
    camera = p @ r.T + t
    if np.any(camera[:,2] <= 0):
        raise ValueError("all points must lie strictly in front of the camera")
    with np.errstate(over='raise', divide='raise', invalid='raise'):
        result = camera[:,:2] / camera[:,2,None] * [fx,fy] + [cx,cy]
    if not np.isfinite(result).all():
        raise ValueError("projection is outside finite arithmetic")
    return result

def backproject(pixels, depths, calibration):
    uv, z = np.asarray(pixels, dtype=float), np.asarray(depths, dtype=float)
    if uv.ndim != 2 or uv.shape[1] != 2 or z.shape != (len(uv),):
        raise ValueError("need Nx2 pixels and one camera-Z depth per pixel")
    if not np.isfinite(uv).all() or not np.isfinite(z).all() or np.any(z <= 0):
        raise ValueError("pixels and positive depths must be finite")
    fx, fy, cx, cy = intrinsics(calibration)
    return np.column_stack(((uv-[cx,cy])/[fx,fy]*z[:,None], z))

if __name__ == '__main__':
    k = [100,120,32,24]
    points = [[1,.5,5],[2,1,10]]
    print('pixels:', project(points,k).tolist())
    print('camera point:', backproject([[52,36]],[5],k).tolist())
    print('camera shifted right:', project(points[:1],k,translation=[-1,0,0]).tolist())
    print('world camera center:', (-np.eye(3).T @ np.array([-1.,0,0])).tolist())
