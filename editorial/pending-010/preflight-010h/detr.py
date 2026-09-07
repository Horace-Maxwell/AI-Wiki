"""Original DETR preparation: rectangular global assignment, not yet a detector."""
import numpy as np


def minimum_assignment(cost):
    """Assign every target row to a distinct query column; return assignment and dual prices.

    Finite, moderate-magnitude costs; target count must not exceed query count.
    This is a primal-dual augmenting-path Hungarian variant, not SciPy's JV implementation.
    """
    c = np.asarray(cost,float)
    if c.ndim != 2 or not np.isfinite(c).all():
        raise ValueError('finite two-dimensional assignment costs required')
    targets,queries = c.shape
    if targets > queries:
        raise ValueError('more targets than query slots; cannot cover every target')
    if targets == 0:
        return np.empty(0,dtype=int),np.empty(0),np.zeros(queries)
    # Feasible prices: u_i + v_j <= c_ij, with v_j <= 0.
    u = np.r_[0.,c.min(axis=1)]
    v = np.zeros(queries+1)
    owner = np.zeros(queries+1,dtype=int)
    predecessor = np.zeros(queries+1,dtype=int)
    for target in range(1,targets+1):
        owner[0] = target  # Column zero is the alternating-tree root, not a query.
        used = np.zeros(queries+1,dtype=bool)
        slack = np.full(queries+1,np.inf)
        column = 0
        while True:
            used[column] = True
            row = owner[column]
            delta,next_column = np.inf,-1
            for j in range(1,queries+1):
                if used[j]:
                    continue
                reduced = c[row-1,j-1]-u[row]-v[j]
                if reduced < slack[j]:
                    slack[j] = reduced
                    predecessor[j] = column
                if slack[j] < delta:
                    delta,next_column = slack[j],j
            if next_column < 0 or not np.isfinite(delta):
                raise ValueError('assignment exceeds numerical range')
            for j in range(queries+1):
                if used[j]:
                    u[owner[j]] += delta
                    v[j] -= delta
                else:
                    slack[j] -= delta
            column = next_column
            if owner[column] == 0:
                break
        # Reverse matched/unmatched edges along the path to a free query.
        while column:
            previous = predecessor[column]
            owner[column] = owner[previous]
            column = previous
    assigned = np.full(targets,-1,dtype=int)
    for j in range(1,queries+1):
        if owner[j]:
            assigned[owner[j]-1] = j-1
    return assigned,u[1:],v[1:]


if __name__ == '__main__':
    probabilities = np.array([[.6,.35,.05],[.25,.05,.7]])
    for name,cost in [('negative probability',-probabilities[:,:2].T),
                      ('negative log probability',-np.log(probabilities[:,:2]).T)]:
        assignment,u,v = minimum_assignment(cost)
        primal = cost[np.arange(len(assignment)),assignment].sum()
        print(name,'queries per target:',assignment.tolist(),
              'cost:',round(float(primal),6),'dual bound:',round(float(u.sum()+v.sum()),6))
