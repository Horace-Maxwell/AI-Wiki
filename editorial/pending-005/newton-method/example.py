import math


def loss(x):
    try:
        return math.expm1(x)-x
    except OverflowError:
        return math.inf


def damped_newton(start,tolerance=1e-10):
    if type(start) not in (int,float) or not math.isfinite(start) or not -10 <= start <= 10:
        raise ValueError('finite real starting value in [-10,10] required')
    if type(tolerance) not in (int,float) or not math.isfinite(tolerance) or not 1e-12 <= tolerance <= 1e-4:
        raise ValueError('tolerance in [1e-12,1e-4] required')
    x=float(start);rows=[]
    for iteration in range(41):
        gradient=math.expm1(x)
        if abs(gradient) <= tolerance:
            return x,rows
        if iteration == 40:
            raise RuntimeError('iteration budget exhausted')
        direction=-gradient/math.exp(x)
        old_loss=loss(x);slope=gradient*direction;step=1.0
        for _ in range(60):
            candidate=x+step*direction;candidate_loss=loss(candidate)
            if math.isfinite(candidate_loss) and candidate_loss <= old_loss+0.25*step*slope:
                break
            step*=0.5
        else:
            raise RuntimeError('line search failed')
        rows.append({'x':x,'next_x':candidate,'loss':old_loss,'next_loss':candidate_loss,
                     'slope':slope,'step':step})
        x=candidate


if __name__ == '__main__':
    start=-4.0
    full_step=start-math.expm1(start)/math.exp(start)
    x,rows=damped_newton(start)
    print('full Newton step increases loss:',loss(full_step)>loss(start))
    print('first accepted step:',rows[0]['step'])
    print('iterations:',len(rows))
    print('final |gradient| <= 1e-10:',abs(math.expm1(x))<=1e-10)
