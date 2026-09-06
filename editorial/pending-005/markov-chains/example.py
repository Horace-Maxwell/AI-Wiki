from fractions import Fraction as F


def propagate(matrix, initial, steps):
    p=[list(row) for row in matrix];mu=list(initial);n=len(p)
    if not 1<=n<=8 or len(mu)!=n or any(len(row)!=n for row in p):
        raise ValueError('square matrix and matching distribution, one to eight states')
    for row in p+[mu]:
        if any(type(x) not in (int,F) or not 0<=x<=1 for x in row) or sum(row,F(0))!=1:
            raise ValueError('rational nonnegative probability rows summing to one required')
    if type(steps) is not int or not 0<=steps<=1000:
        raise ValueError('integer step count in [0,1000] required')
    p=[list(map(F,row)) for row in p];mu=list(map(F,mu))
    for _ in range(steps):
        mu=[sum((mu[i]*p[i][j] for i in range(n)),F(0)) for j in range(n)]
    return mu


if __name__ == '__main__':
    p=[[F(4,5),F(1,5)],[F(3,10),F(7,10)]]
    stationary=[F(3,5),F(2,5)]
    print('stationary check:',propagate(p,stationary,1))
    for t in [0,1,2,4,8]:
        mu=propagate(p,[1,0],t)
        print('time',t,'P(state0):',mu[0],'closed form:',F(3,5)+F(2,5)*F(1,2)**t)
    flip=[[0,1],[1,0]]
    print('periodic state0 probabilities:',[str(propagate(flip,[1,0],t)[0]) for t in range(6)])
    identity=[[1,0],[0,1]]
    print('identity retains initial distribution:',propagate(identity,[F(1,4),F(3,4)],100))
    cycle=[[0,1,0],[0,0,1],[1,0,0]]
    print('directed-cycle stationary:',propagate(cycle,[F(1,3)]*3,1))
