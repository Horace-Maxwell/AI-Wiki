from fractions import Fraction as F
from itertools import combinations
from math import comb


def permutation_test(a, b, alternative='greater'):
    a, b = list(a), list(b)
    values = a+b; n = len(values); k = len(a)
    if not a or not b or n > 12:
        raise ValueError('nonempty groups, at most twelve total observations')
    if any(type(x) not in (int, F) for x in values):
        raise ValueError('rational observations required')
    if alternative not in ('greater', 'absolute'):
        raise ValueError('choose greater or absolute')
    values = list(map(F, values)); total = sum(values, F(0))
    def difference(indices):
        part = sum((values[i] for i in indices), F(0))
        return part/k - (total-part)/(n-k)
    observed = difference(range(k))
    threshold = observed if alternative == 'greater' else abs(observed)
    extreme = 0
    for indices in combinations(range(n), k):
        statistic = difference(indices)
        score = statistic if alternative == 'greater' else abs(statistic)
        extreme += score >= threshold
    count = comb(n,k)
    return observed, F(extreme,count), extreme, count


if __name__ == '__main__':
    for direction in ('greater','absolute'):
        print(direction, permutation_test([4,5,6],[1,2,3],direction))
    print('tied values:', permutation_test([1,1],[0,0]))
    print('unequal groups, absolute:', permutation_test([0],[1,3],'absolute'))
    print('all equal:', permutation_test([2,2],[2]))
