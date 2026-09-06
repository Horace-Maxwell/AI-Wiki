from fractions import Fraction as F


def adjust(values, method):
    p = list(values)
    if not 1 <= len(p) <= 1000:
        raise ValueError('one to 1000 p-values required')
    if any(type(x) not in (int, F) or not 0 <= x <= 1 for x in p):
        raise ValueError('rational p-values in [0,1] required')
    if method not in ('bonferroni', 'holm', 'bh', 'by'):
        raise ValueError('unknown method')
    p = list(map(F, p)); m = len(p)
    order = sorted(range(m), key=p.__getitem__)
    result = [F(0)] * m
    if method == 'bonferroni':
        return [min(F(1), m*x) for x in p]
    if method == 'holm':
        bound = F(0)
        for rank, index in enumerate(order):
            bound = max(bound, (m-rank)*p[index])
            result[index] = min(F(1), bound)
    else:
        scale = sum((F(1,j) for j in range(1,m+1)), F(0)) if method == 'by' else F(1)
        bound = F(1)
        for rank in range(m-1, -1, -1):
            index = order[rank]
            bound = min(bound, scale*m*p[index]/(rank+1))
            result[index] = bound
    return result


if __name__ == '__main__':
    p = [F(1,1000), F(12,1000), F(18,1000), F(4,100), F(20,100)]
    for method in ('bonferroni', 'holm', 'bh', 'by'):
        adjusted = adjust(p, method)
        print(method, [str(x) for x in adjusted],
              'rejected:', [i+1 for i,x in enumerate(adjusted) if x <= F(1,20)])
    print('independent all-null unadjusted error:', f'{float(1-F(19,20)**20):.6f}')
