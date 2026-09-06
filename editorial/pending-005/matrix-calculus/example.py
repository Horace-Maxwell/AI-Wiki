from fractions import Fraction as F


def matrix(rows):
    if not isinstance(rows, (list, tuple)) or not rows:
        raise ValueError('nonempty rectangular matrix required')
    if any(not isinstance(r, (list, tuple)) or not r for r in rows):
        raise ValueError('nonempty rows required')
    if any(len(r) != len(rows[0]) for r in rows):
        raise ValueError('ragged matrix')
    if any(type(v) not in (int, F) for r in rows for v in r):
        raise ValueError('integer or Fraction entries required')
    return [[F(v) for v in r] for r in rows]


def loss_gradient(x, w, y):
    x, w, y = map(matrix, (x, w, y))
    n, d, p = len(x), len(x[0]), len(w[0])
    if len(w) != d or len(y) != n or len(y[0]) != p:
        raise ValueError('expected X(n,d), W(d,p), Y(n,p)')
    residual = [[sum(x[i][k]*w[k][j] for k in range(d))-y[i][j]
                 for j in range(p)] for i in range(n)]
    loss = sum(v*v for row in residual for v in row)/(2*n)
    gradient = [[sum(x[i][k]*residual[i][j] for i in range(n))/n
                 for j in range(p)] for k in range(d)]
    return loss, gradient


if __name__ == '__main__':
    x, w, y = [[1,2],[0,1]], [[1,-1],[2,0]], [[3,1],[1,-2]]
    loss, gradient = loss_gradient(x,w,y)
    h, direction = F(1,2), [[1,0],[0,-1]]
    moved = [[w[i][j]+h*direction[i][j] for j in range(2)] for i in range(2)]
    slope = sum(gradient[i][j]*direction[i][j] for i in range(2) for j in range(2))
    moved_loss, _ = loss_gradient(x,moved,y)
    assert (loss,slope,moved_loss) == (F(13,4),F(2),F(37,8))
    print('loss:',loss)
    print('gradient:',[[str(v) for v in row] for row in gradient])
    print('directional derivative:',slope)
    print('loss at h=1/2:',moved_loss)
