import numpy as np

def center(x):
    x = np.asarray(x, dtype=float)
    if x.ndim != 2 or len(x) < 2 or not np.isfinite(x).all():
        raise ValueError("Expected a finite matrix with at least two samples")
    return x - x.mean(axis=0, keepdims=True)

def cka(x, y):
    x, y = center(x), center(y)
    if len(x) != len(y):
        raise ValueError("Rows must refer to the same samples")
    a, b = np.linalg.norm(x.T @ x), np.linalg.norm(y.T @ y)
    if a == 0 or b == 0:
        raise ValueError("CKA is undefined for a zero centered Gram matrix")
    return np.linalg.norm(x.T @ y)**2 / (a * b)

def distances(x):
    return ((x[:, None, :] - x[None, :, :])**2).sum(axis=2)

def basis(x):
    x = center(x)
    u, s, _ = np.linalg.svd(x, full_matrices=False)
    tol = np.finfo(float).eps * max(x.shape) * s[0]
    return u[:, s > tol]

def gradient(x, y):
    x, y = center(x), center(y)
    a, b = np.linalg.norm(x.T @ x), np.linalg.norm(y.T @ y)
    n = np.linalg.norm(x.T @ y)**2
    if a == 0 or b == 0:
        raise ValueError("Undefined gradient")
    g = 2 * y @ (y.T @ x) / (a*b) - 2*n*x @ (x.T @ x)/(a**3*b)
    return g - g.mean(axis=0)

X = np.array([[-2.,0.],[-1.,1.],[0.,-1.],[0.,1.],[1.,-1.],[2.,0.]])
Q = np.array([[0.,-1.],[1.,0.]])
STRETCH = np.diag([5.,.2])

def main():
    for name, y in [("rotation", X@Q), ("translation", X+np.array([7.,-3.])),
                    ("stretch", X@STRETCH), ("row permutation", X[[1,0,2,3,4,5]])]:
        print(name, "CKA", round(cka(X,y),9),
              "max squared-distance change", round(np.abs(distances(X)-distances(y)).max(),6))
    rng = np.random.default_rng(4)
    x, y = rng.normal(size=(6,8)), rng.normal(size=(6,9))
    u, v = basis(x), basis(y)
    print("centered ranks", u.shape[1], v.shape[1])
    print("full-space CCA", np.round(np.linalg.svd(u.T@v,compute_uv=False),9))
    print("wide independent CKA", round(cka(x,y),9))

if __name__ == '__main__':
    main()
