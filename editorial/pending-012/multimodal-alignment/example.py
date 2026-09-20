"""Original orthogonal alignment and an unobserved-direction counterexample."""
import json
import numpy as np


def matrix(x):
    x = np.asarray(x, dtype=float)
    if x.ndim != 2 or not 1 <= min(x.shape) or max(x.shape) > 256 or not np.isfinite(x).all():
        raise ValueError('Expected bounded finite matrix')
    return x


def align(x, anchor):
    x, anchor = matrix(x), matrix(anchor)
    if x.shape != anchor.shape: raise ValueError('Paired shapes must match')
    u, s, vt = np.linalg.svd(x.T @ anchor)
    return u @ vt, s


def retrieval(x, y):
    x, y = matrix(x), matrix(y)
    if x.shape != y.shape: raise ValueError('One corresponding target per query')
    nx, ny = np.linalg.norm(x, axis=1), np.linalg.norm(y, axis=1)
    if np.any(nx == 0) or np.any(ny == 0): raise ValueError('Zero embedding')
    scores = (x/nx[:, None]) @ (y/ny[:, None]).T
    return float(np.mean(scores.argmax(axis=1) == np.arange(len(x)))), scores


def paired_loss(x, anchor, w):
    x, anchor, w = matrix(x), matrix(anchor), matrix(w)
    if x.shape != anchor.shape or w.shape != (x.shape[1], x.shape[1]): raise ValueError('Invalid shapes')
    return float(np.mean((x @ w-anchor)**2))


def rotation(angle):
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[c, -s], [s, c]])


def geometry(offset=0):
    a = (np.arange(8)+offset)*np.pi/4
    return np.stack([np.cos(a), np.sin(a)], axis=1)


def demo():
    anchor = geometry(); audio = anchor @ rotation(.8); text = anchor @ rotation(-.5)
    wa, _ = align(audio, anchor); wt, _ = align(text, anchor)
    held = geometry(.5)
    bad, _ = align(audio, np.roll(anchor, 2, axis=0))
    # Anchors on the horizontal axis cannot distinguish a vertical reflection.
    observed = np.array([[-1., 0], [1., 0]])
    identity, flip = np.eye(2), np.diag([1., -1.])
    unseen = np.array([[0., 1], [0., -1]])
    losses = [paired_loss(observed, observed, w) for w in [identity, flip]]
    scores = [retrieval(unseen @ w, unseen)[0] for w in [identity, flip]]
    common = rotation(.37)
    before = retrieval(audio @ wa, text @ wt)[1]
    after = retrieval(audio @ wa @ common, text @ wt @ common)[1]
    return dict(before_accuracy=retrieval(audio, text)[0], aligned_accuracy=retrieval(audio @ wa, text @ wt)[0],
                heldout_accuracy=retrieval(held @ rotation(.8) @ wa, held @ rotation(-.5) @ wt)[0],
                mispaired_accuracy=retrieval(audio @ bad, text @ wt)[0],
                paired_mse=paired_loss(audio, anchor, wa), singular_values=align(audio, anchor)[1].tolist(),
                rank_deficient_losses=losses, rank_deficient_unseen_accuracy=scores,
                common_rotation_error=float(abs(before-after).max()),
                anchor=anchor.tolist(), audio=audio.tolist(), aligned=(audio @ wa).tolist(),
                scope='Closed-form paired orthogonal fits, not ImageBind training or a universal transfer theorem.')


if __name__ == '__main__': print(json.dumps(demo(), indent=2))
