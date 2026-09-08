"""Original NumPy teaching tracker and single-class sequence metrics.

Supplied detections, center-only constant velocity, no detector/Re-ID training.
HOTA matching follows the pinned TrackEval score convention, not paper Eq. 15.
No benchmark preprocessing, ignored regions, camera fusion, or class averaging.
"""
import json
from dataclasses import dataclass
import numpy as np


def array(value, shape=None):
    a = np.asarray(value, dtype=float)
    if not np.isfinite(a).all() or (shape is not None and a.shape != shape):
        raise ValueError('Expected finite data with the stated shape')
    return a


def boxes(value):
    b = array(value)
    if b.size == 0:
        return b.reshape(0, 4)
    if b.ndim != 2 or b.shape[1] != 4 or np.any(b[:, 2:] <= b[:, :2]):
        raise ValueError('Boxes require x2 > x1 and y2 > y1')
    return b


def iou(a, b):
    a, b = boxes(a), boxes(b)
    intersection = np.maximum(0, np.minimum(a[:, None, 2:], b[None, :, 2:]) -
                              np.maximum(a[:, None, :2], b[None, :, :2])).prod(2)
    area_a, area_b = (a[:, 2:] - a[:, :2]).prod(1), (b[:, 2:] - b[:, :2]).prod(1)
    return intersection / (area_a[:, None] + area_b[None, :] - intersection)


def assignment(cost):
    """Minimum-cost rectangular assignment; all rows of the smaller side match.

    Primal/dual augmenting paths, O(min(n,m)^2 max(n,m)); ties scan low indices.
    """
    c = array(cost)
    if c.ndim != 2:
        raise ValueError('Expected a cost matrix')
    if not min(c.shape):
        return []
    if c.shape[0] > c.shape[1]:
        return sorted((j, i) for i, j in assignment(c.T))
    n, m = c.shape
    u, v = np.zeros(n + 1), np.zeros(m + 1)
    owner = np.zeros(m + 1, dtype=int)
    for row in range(1, n + 1):
        owner[0] = row
        column = 0
        distance = np.full(m + 1, np.inf)
        parent = np.zeros(m + 1, dtype=int)
        visited = np.zeros(m + 1, dtype=bool)
        while True:
            visited[column] = True
            active = owner[column]
            step, next_column = np.inf, 0
            for j in range(1, m + 1):
                if not visited[j]:
                    reduced = c[active - 1, j - 1] - u[active] - v[j]
                    if reduced < distance[j]:
                        distance[j], parent[j] = reduced, column
                    if distance[j] < step:
                        step, next_column = distance[j], j
            for j in range(m + 1):
                if visited[j]:
                    u[owner[j]] += step
                    v[j] -= step
                else:
                    distance[j] -= step
            column = next_column
            if owner[column] == 0:
                break
        while column:
            previous = parent[column]
            owner[column] = owner[previous]
            column = previous
    return sorted((int(owner[j] - 1), j - 1) for j in range(1, m + 1) if owner[j])


def gated_matching(similarity, threshold):
    """Maximize eligible match count, then summed similarity; unmatched allowed."""
    s = array(similarity)
    if s.ndim != 2 or np.any((s < 0) | (s > 1)) or not 0 <= threshold <= 1:
        raise ValueError('Similarity and threshold must lie in [0,1]')
    n, m = s.shape
    reward = np.zeros((n + m, n + m))
    eligible = s >= threshold
    reward[:n, :m] = np.where(eligible, min(n, m) + 1 + s, -1)
    return [(i, j) for i, j in assignment(-reward) if i < n and j < m and eligible[i, j]]


def predict(mean, covariance, dt, acceleration_variance=0.05):
    mean, covariance = array(mean, (4,)), array(covariance, (4, 4))
    if not np.isfinite([dt, acceleration_variance]).all() or dt <= 0 or acceleration_variance < 0:
        raise ValueError('Positive elapsed time and nonnegative process variance required')
    f = np.eye(4)
    f[:2, 2:] = dt * np.eye(2)
    # One independent, constant random acceleration per axis during this interval.
    g = np.vstack((0.5 * dt * dt * np.eye(2), dt * np.eye(2)))
    return f @ mean, f @ covariance @ f.T + acceleration_variance * g @ g.T


def update(mean, covariance, measurement, measurement_variance=0.2):
    mean, covariance, z = array(mean, (4,)), array(covariance, (4, 4)), array(measurement, (2,))
    if not np.isfinite(measurement_variance) or measurement_variance <= 0:
        raise ValueError('Positive measurement variance required')
    innovation_cov = covariance[:2, :2] + measurement_variance * np.eye(2)
    gain = np.linalg.solve(innovation_cov, covariance[:2, :]).T
    corrected = mean + gain @ (z - mean[:2])
    # Joseph form includes measurement noise and preserves covariance structure.
    residual = np.eye(4)
    residual[:, :2] -= gain
    p = residual @ covariance @ residual.T + measurement_variance * gain @ gain.T
    return corrected, (p + p.T) / 2


@dataclass
class Track:
    identity: int
    mean: np.ndarray
    covariance: np.ndarray
    size: np.ndarray
    misses: int = 0
    hits: int = 1

    def box(self):
        return np.r_[self.mean[:2] - self.size / 2, self.mean[:2] + self.size / 2]


class Tracker:
    """Two score passes with explicit lifetimes; deliberately not full ByteTrack.

    High >= high_threshold; low <= score < high. Low boxes never start tracks.
    Low pass is only for tracks observed in the immediately previous frame.
    A missing track is retained for at most max_misses frames but never emitted.
    """
    def __init__(self, low=0.1, high=0.6, overlap=0.2, max_misses=2, min_hits=2):
        if not (0 <= low < high <= 1 and 0 <= overlap <= 1):
            raise ValueError('Invalid thresholds')
        if type(max_misses) is not int or max_misses < 0 or type(min_hits) is not int or min_hits < 1:
            raise ValueError('Invalid lifetime settings')
        self.low, self.high, self.overlap = low, high, overlap
        self.max_misses, self.min_hits = max_misses, min_hits
        self.tracks, self.next_id, self.time = [], 1, None

    def step(self, time, detections):
        d = array(detections)
        if d.size == 0:
            d = d.reshape(0, 5)
        if d.ndim != 2 or d.shape[1] != 5 or np.any((d[:, 4] < 0) | (d[:, 4] > 1)):
            raise ValueError('Detections are rows x1,y1,x2,y2,score')
        boxes(d[:, :4])
        if not np.isfinite(time) or (self.time is not None and time <= self.time):
            raise ValueError('Timestamps must increase')
        dt = 1.0 if self.time is None else time - self.time
        self.time = time
        for t in self.tracks:
            t.mean, t.covariance = predict(t.mean, t.covariance, dt)
            t.misses += 1
        high_ids = np.flatnonzero(d[:, 4] >= self.high).tolist()
        low_ids = np.flatnonzero((d[:, 4] >= self.low) & (d[:, 4] < self.high)).tolist()
        remaining = list(range(len(self.tracks)))
        def associate(track_ids, detection_ids):
            tb = [self.tracks[i].box() for i in track_ids]
            matches = gated_matching(iou(tb, d[detection_ids, :4]), self.overlap)
            used_t, used_d = set(), set()
            for a, b in matches:
                i, j = track_ids[a], detection_ids[b]
                t = self.tracks[i]
                t.mean, t.covariance = update(t.mean, t.covariance, (d[j, :2] + d[j, 2:4]) / 2)
                t.size, t.misses, t.hits = d[j, 2:4] - d[j, :2], 0, t.hits + 1
                used_t.add(i); used_d.add(j)
            return used_t, used_d
        used_t, used_d = associate(remaining, high_ids)
        remaining = [i for i in remaining if i not in used_t]
        associate([i for i in remaining if self.tracks[i].misses == 1], low_ids)
        for j in high_ids:
            if j not in used_d:
                center, size = (d[j, :2] + d[j, 2:4]) / 2, d[j, 2:4] - d[j, :2]
                self.tracks.append(Track(self.next_id, np.r_[center, 0., 0.], np.diag([1., 1., 10., 10.]), size))
                self.next_id += 1
        self.tracks = [t for t in self.tracks if t.misses <= self.max_misses and
                       not (t.hits < self.min_hits and t.misses)]
        return {t.identity: t.box().tolist() for t in self.tracks if t.misses == 0 and t.hits >= self.min_hits}


def template_scores(template, search):
    """Valid zero-mean normalized raw-pixel correlation, without learned features."""
    z, x = array(template), array(search)
    if z.ndim != 2 or x.ndim != 2 or min(z.shape) == 0 or np.any(np.array(x.shape) < z.shape):
        raise ValueError('Template must fit the two-dimensional search image')
    z = z - z.mean()
    norm = np.linalg.norm(z)
    if norm == 0:
        raise ValueError('Constant template has no normalized contrast')
    h, w = z.shape
    result = np.zeros((x.shape[0] - h + 1, x.shape[1] - w + 1))
    for i, j in np.ndindex(result.shape):
        patch = x[i:i+h, j:j+w]
        patch = patch - patch.mean()
        denom = norm * np.linalg.norm(patch)
        result[i, j] = (z * patch).sum() / denom if denom else 0
    return result



def kernel_shift_response(template, search, target, regularization=0.1, sigma=1.0):
    """Gaussian kernel ridge regression on all 1D circular shifts.

    Output j scores np.roll(search, j). This is a cyclic alignment core,
    not a full image KCF tracker with cropping, windows and model updates.
    """
    x, z, y = array(template), array(search), array(target)
    if x.ndim != 1 or not x.size or x.shape != z.shape or x.shape != y.shape:
        raise ValueError('Three equally sized, nonempty vectors required')
    if not np.isfinite([regularization,sigma]).all() or regularization <= 0 or sigma <= 0:
        raise ValueError('Positive ridge coefficient and kernel scale required')
    def kernel(a,b):
        products = np.fft.ifft(np.fft.fft(a)*np.fft.fft(b).conj()).real
        squared = np.maximum(0, a@a + b@b - 2*products)
        return np.exp(-squared/(sigma*sigma))
    spectrum = np.fft.fft(kernel(x,x))
    dual = np.fft.fft(y)/(spectrum + regularization)
    return np.fft.ifft(dual*np.fft.fft(kernel(x,z))).real


def sequence_data(truth, prediction):
    """One class, one sequence; frame dictionaries map integer identity to xyxy."""
    if len(truth) != len(prediction):
        raise ValueError('Frame counts must match')
    for frame in list(truth) + list(prediction):
        if any(type(k) is not int for k in frame):
            raise ValueError('Identity keys must be integers')
        boxes(list(frame.values()))
    gids = sorted(set().union(*(set(f) for f in truth)))
    pids = sorted(set().union(*(set(f) for f in prediction)))
    gi, pi = {k:i for i,k in enumerate(gids)}, {k:i for i,k in enumerate(pids)}
    frames, gc, pc = [], np.zeros(len(gids)), np.zeros(len(pids))
    for g, p in zip(truth, prediction):
        gs, ps = sorted(g), sorted(p)
        a, b = [gi[k] for k in gs], [pi[k] for k in ps]
        gc[a] += 1; pc[b] += 1
        frames.append((a, b, iou([g[k] for k in gs], [p[k] for k in ps])))
    return frames, gc, pc


def metrics(truth, prediction, threshold=0.5):
    """MOTA with previous-frame preference, global IDF1, TrackEval-style HOTA.

    MOTA is None with no ground truth; empty-sequence IDF1/HOTA are zero.
    Last observed match is kept for counting switches across gaps; frame preference
    is reset each frame. This explicit gap rule differs from some evaluators.
    """
    if not np.isfinite(threshold) or not 0 < threshold <= 1:
        raise ValueError('Threshold must lie in (0,1]')
    frames, gc, pc = sequence_data(truth, prediction)
    potential, soft = np.zeros((len(gc), len(pc))), np.zeros((len(gc), len(pc)))
    previous, last, tp, switches = {}, {}, 0, 0
    for a, b, s in frames:
        ix = np.ix_(a, b)
        potential[ix] += s >= threshold
        denominator = s.sum(1)[:, None] + s.sum(0)[None, :] - s
        soft[ix] += np.divide(s, denominator, out=np.zeros_like(s), where=denominator > np.finfo(float).eps)
        score = s.copy()
        for i, g in enumerate(a):
            for j, p in enumerate(b):
                score[i, j] += 1000 * (previous.get(g) == p)
        score[s < threshold] = 0
        current = {}
        for i, j in assignment(-score):
            if score[i, j] > 0:
                g, p = a[i], b[j]
                tp += 1
                switches += g in last and last[g] != p
                current[g] = p
                last[g] = p
        previous = current
    ng, npred = int(gc.sum()), int(pc.sum())
    idtp = int(sum(potential[i,j] for i,j in assignment(-potential)))
    alignment = np.divide(soft, gc[:,None] + pc[None,:] - soft,
                          out=np.zeros_like(soft), where=(gc[:,None]+pc[None,:]-soft) > 0)
    selected = []
    for a, b, s in frames:
        selected.append(assignment(-(alignment[np.ix_(a,b)] * s)))
    curve = []
    for alpha in np.arange(1,20) / 20:
        count = np.zeros_like(soft)
        for (a,b,s), pairs in zip(frames, selected):
            for i,j in pairs:
                if s[i,j] >= alpha - np.finfo(float).eps:
                    count[a[i],b[j]] += 1
        htp = float(count.sum())
        association = np.divide(count, gc[:,None]+pc[None,:]-count,
                                out=np.zeros_like(count), where=(gc[:,None]+pc[None,:]-count) > 0)
        assa = float((count*association).sum()/htp) if htp else 0.
        deta = htp / (ng+npred-htp) if ng+npred-htp else 0.
        curve.append({'alpha':float(alpha),'DetA':deta,'AssA':assa,'HOTA':float(np.sqrt(deta*assa))})
    return {'TP':tp,'FN':ng-tp,'FP':npred-tp,'IDSW':int(switches),
            'MOTA':1-(ng+npred-2*tp+switches)/ng if ng else None,
            'IDTP':idtp,'IDFN':ng-idtp,'IDFP':npred-idtp,
            'IDF1':2*idtp/(ng+npred) if ng+npred else 0.,
            'HOTA':float(np.mean([c['HOTA'] for c in curve])),'curve':curve}


def demo():
    z = np.array([[0.,1.],[2.,0.]])
    x = np.zeros((5,7)); x[2:4,3:5] = z
    response = template_scores(z,x)
    best = np.unravel_index(response.argmax(),response.shape)
    def box(cx): return [cx-1,0,cx+1,2]
    scores = [.9,.9,.3,.9]
    kept, discarded = Tracker(min_hits=1), Tracker(low=.6-1e-6,min_hits=1)
    sequences = [[],[]]
    for i,score in enumerate(scores):
        detection = [box(.3*i)+[score]]
        sequences[0].append(kept.step(float(i),detection))
        sequences[1].append(discarded.step(float(i),detection))
    truth = [{1:box(.3*i)} for i in range(4)]
    # Exact boxes throughout: identity swap is the only change.
    gt = [{1:box(0),2:box(5)} for _ in range(4)]
    swapped = [dict(f) if t<2 else {2:f[1],1:f[2]} for t,f in enumerate(gt)]
    mismatch = metrics(gt,swapped)
    summary = lambda result: {k:v for k,v in result.items() if k!='curve'}
    cyclic = np.array([0.,1.,.2,0.,0.,0.,0.,0.])
    cyclic_scores = kernel_shift_response(cyclic,np.roll(cyclic,2),np.eye(8)[0])
    return {'cyclic_alignment_roll':int(cyclic_scores.argmax()),
            'cyclic_alignment_peak':float(cyclic_scores.max()),'template_peak_yx':[int(v) for v in best], 'template_peak_score':float(response[best]),
            'scores':scores,'recovered_ids':[list(f) for f in sequences[0]],
            'discarded_ids':[list(f) for f in sequences[1]],
            'recovered_metrics':summary(metrics(truth,sequences[0])),
            'discarded_metrics':summary(metrics(truth,sequences[1])),
            'perfect_boxes_swapped_ids':summary(mismatch),
            'swap_at_half':mismatch['curve'][9],
            'gated_counterexample':gated_matching([[.9,.6],[.6,.49]],.5)}


if __name__ == '__main__':
    print(json.dumps(demo(),indent=2))
