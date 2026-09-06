from fractions import Fraction as F


def project_sum(values,total):
    if type(values) not in (list,tuple) or not 1 <= len(values) <= 32:
        raise ValueError('1 to 32 target coordinates required')
    if any(type(v) not in (int,F) for v in (*values,total)):
        raise ValueError('integer or Fraction inputs required')
    a=[F(v) for v in values];total=F(total)
    multiplier=(sum(a)-total)/len(a)
    x=[v-multiplier for v in a]
    loss=sum((u-v)**2 for u,v in zip(x,a))/2
    assert sum(x)==total
    assert all(u-v+multiplier==0 for u,v in zip(x,a))
    return x,multiplier,loss


if __name__ == '__main__':
    for total in (2,3):
        x,nu,loss=project_sum([3,1],total)
        print('total='+str(total),'x='+str([str(v) for v in x]),
              'multiplier='+str(nu),'loss='+str(loss))
    x,nu,loss=project_sum([3,1],2)
    for t in (F(-2),F(1,2),F(3)):
        z=[x[0]+t,x[1]-t]
        other=sum((u-v)**2 for u,v in zip(z,[3,1]))/2
        assert other==loss+t*t
    print('feasible-direction loss = optimum + t^2')
