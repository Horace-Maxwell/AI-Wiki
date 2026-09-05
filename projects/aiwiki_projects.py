"""Small, reproducible AI teaching baselines. Python 3.10+, standard library only.

All data are synthetic or authored in this file. Results demonstrate a method,
not performance on real-world benchmarks. Run with --project NAME.
"""
import argparse
import io
import json
import math
import random
from collections import Counter, defaultdict


def mean(values):
    return sum(values) / len(values)


def sigmoid(value):
    return 1 / (1 + math.exp(-max(-40, min(40, value))))


def tabular_data(seed, count=400):
    rng = random.Random(seed)
    rows = []
    for _ in range(count):
        x = [rng.uniform(-2, 2), rng.uniform(-2, 2)]
        y = int(1.5 * x[0] - 0.8 * x[1] + rng.gauss(0, 0.3) > 0)
        rows.append((x, y))
    return rows


def fit_logistic(rows, iterations=300, keep_signal=True):
    weights = [0.0, 0.0, 0.0]
    for _ in range(iterations):
        gradients = [0.0, 0.0, 0.0]
        for x, y in rows:
            features = [1.0, x[0] if keep_signal else 0.0, x[1]]
            error = sigmoid(sum(w * v for w, v in zip(weights, features))) - y
            for j in range(3):
                gradients[j] += error * features[j]
        weights = [w - 0.2 * g / len(rows) for w, g in zip(weights, gradients)]
    return weights


def evaluate_logistic(weights, rows, keep_signal=True):
    return mean([int(sigmoid(weights[0] + weights[1] * (x[0] if keep_signal else 0)
                              + weights[2] * x[1]) >= 0.5) == y for x, y in rows])


def tabular(seed):
    train, test = tabular_data(seed, 250), tabular_data(seed + 1, 150)
    weights = fit_logistic(train)
    majority = int(mean([y for _, y in train]) >= 0.5)
    return {"test_accuracy": evaluate_logistic(weights, test),
            "majority_baseline": mean([y == majority for _, y in test]),
            "train_size": len(train), "test_size": len(test)}


def image_classification(seed):
    rng = random.Random(seed)
    def dataset(n):
        rows = []
        for i in range(n):
            label = i % 2
            image = [float((r == 3 if label == 0 else c == 3)) + rng.gauss(0, 0.3)
                     for r in range(8) for c in range(8)]
            rows.append((image, label))
        return rows
    train, test = dataset(80), dataset(40)
    centers = [[mean([x[j] for x, y in train if y == k]) for j in range(64)]
               for k in range(2)]
    def predict(x):
        return min(range(2), key=lambda k: sum((u - v) ** 2 for u, v in zip(x, centers[k])))
    return {"test_accuracy": mean([predict(x) == y for x, y in test]),
            "majority_baseline": 0.5, "train_size": 80, "test_size": 40}


def text_classification(seed):
    del seed
    train = [("fast reliable friendly", 1), ("excellent helpful service", 1),
             ("friendly helpful reliable", 1), ("fast excellent service", 1),
             ("slow broken rude", 0), ("poor unreliable service", 0),
             ("rude poor broken", 0), ("slow unreliable service", 0)]
    test = [("fast helpful", 1), ("friendly excellent", 1),
            ("slow poor", 0), ("rude broken service", 0)]
    counts = {k: Counter(w for text, y in train if y == k for w in text.split())
              for k in range(2)}
    vocab = set(counts[0]) | set(counts[1])
    def predict(text):
        scores = [sum(math.log((counts[k][w] + 1) /
                              (sum(counts[k].values()) + len(vocab)))
                      for w in text.split() if w in vocab) for k in range(2)]
        return int(scores[1] >= scores[0])
    return {"test_accuracy": mean([predict(x) == y for x, y in test]),
            "test_size": len(test), "vocabulary_size": len(vocab)}


def time_series(seed):
    rng = random.Random(seed)
    values = [2 * math.sin(2 * math.pi * t / 12) + 0.03 * t + rng.gauss(0, .08)
              for t in range(120)]
    test_times = range(96, 120)
    return {"seasonal_naive_mse": mean([(values[t] - values[t-12])**2 for t in test_times]),
            "last_value_mse": mean([(values[t] - values[t-1])**2 for t in test_times]),
            "evaluation_steps": 24}


def recommendation(seed):
    rng = random.Random(seed)
    ratings = [(u, i, 1 + .15 * u + .35 * i + rng.gauss(0, .05))
               for u in range(8) for i in range(8)]
    train = [r for r in ratings if r[1] != r[0]]
    test = [r for r in ratings if r[1] == r[0]]
    average = mean([r for _, _, r in train])
    ub, ib = [0.] * 8, [0.] * 8
    for _ in range(10):
        ub = [mean([r-average-ib[i] for user, i, r in train if user == u]) for u in range(8)]
        ib = [mean([r-average-ub[u] for u, item, r in train if item == i]) for i in range(8)]
    return {"test_rmse": math.sqrt(mean([(r-average-ub[u]-ib[i])**2 for u, i, r in test])),
            "global_mean_rmse": math.sqrt(mean([(r-average)**2 for _, _, r in test])),
            "test_size": len(test)}


def retrieval(seed):
    del seed
    docs = ["attention combines token values with similarity weights",
            "gradient descent updates parameters using derivatives",
            "bayesian inference updates a prior using evidence",
            "convolution shares local image filters across positions"]
    queries = [("token attention", 0), ("gradient derivatives", 1),
               ("prior evidence", 2), ("image filters", 3)]
    terms = [Counter(d.split()) for d in docs]
    vocab = set().union(*(set(t) for t in terms))
    idf = {w: math.log((1+len(docs))/(1+sum(w in t for t in terms)))+1 for w in vocab}
    def vector(text):
        c = Counter(text.split())
        raw = {w: c[w]*idf[w] for w in c if w in idf}
        norm = math.sqrt(sum(v*v for v in raw.values())) or 1
        return {w: v/norm for w, v in raw.items()}
    vectors = [vector(d) for d in docs]
    def rank(query):
        q = vector(query)
        return sorted(range(len(docs)), key=lambda i: -sum(v*vectors[i].get(w, 0) for w, v in q.items()))
    return {"recall_at_1": mean([rank(q)[0] == relevant for q, relevant in queries]),
            "queries": len(queries), "documents": len(docs)}


def small_language_model(seed):
    rng = random.Random(seed)
    text = ("the cat sat on the mat. the dog sat on the rug. " * 20)
    test = "the cat sat on the rug. "
    alphabet = sorted(set(text))
    counts = defaultdict(Counter)
    for a, b in zip(text, text[1:]):
        counts[a][b] += 1
    def probability(a, b):
        return (counts[a][b]+1)/(sum(counts[a].values())+len(alphabet))
    nll = -mean([math.log(probability(a, b)) for a, b in zip(test, test[1:])])
    generated = "t"
    for _ in range(60):
        generated += rng.choices(alphabet, [probability(generated[-1], c) for c in alphabet])[0]
    return {"test_perplexity": math.exp(nll), "uniform_perplexity": len(alphabet),
            "generated_sample": generated}


def generative(seed):
    rng = random.Random(seed)
    train = [rng.gauss(2, .7) for _ in range(500)]
    mu = mean(train)
    sigma = math.sqrt(mean([(x-mu)**2 for x in train]))
    samples = [rng.gauss(mu, sigma) for _ in range(1000)]
    return {"fitted_mean": mu, "fitted_std": sigma,
            "generated_mean": mean(samples), "training_samples": len(train)}


def reinforcement_learning(seed):
    rng = random.Random(seed)
    q = [[0., 0.] for _ in range(5)]
    for _ in range(200):
        state = 0
        for _ in range(80):
            action = rng.randrange(2) if rng.random() < .2 else int(q[state][1] >= q[state][0])
            nxt = max(0, min(4, state + (1 if action else -1)))
            terminal = nxt == 4
            target = (1 if terminal else -.01) + (0 if terminal else .95*max(q[nxt]))
            q[state][action] += .3 * (target-q[state][action])
            state = nxt
            if terminal:
                break
    state, steps = 0, 0
    while state != 4 and steps < 20:
        action = int(q[state][1] >= q[state][0])
        state = max(0, min(4, state + (1 if action else -1)))
        steps += 1
    return {"goal_reached": state == 4, "greedy_steps": steps, "optimal_steps": 4}


def causal(seed):
    rng = random.Random(seed)
    rows = []
    for _ in range(4000):
        group = int(rng.random() < .5)
        treatment = int(rng.random() < (.85 if group else .15))
        outcome = 2*treatment + 4*group + rng.gauss(0, .1)
        rows.append((group, treatment, outcome))
    naive = mean([y for c, t, y in rows if t]) - mean([y for c, t, y in rows if not t])
    adjusted = sum(sum(c == g for c, _, _ in rows)/len(rows) *
                   (mean([y for c, t, y in rows if c == g and t]) -
                    mean([y for c, t, y in rows if c == g and not t])) for g in [0, 1])
    return {"unadjusted_difference": naive, "adjusted_effect": adjusted, "true_effect": 2.0}


def prediction_app(environ, start_response):
    """Local teaching WSGI API, POST /predict, JSON {features: [number, number]}."""
    try:
        if environ.get('PATH_INFO') != '/predict':
            start_response('404 Not Found', [('Content-Type', 'application/json')])
            return [b'{"error":"not found"}']
        if environ.get('REQUEST_METHOD') != 'POST':
            start_response('405 Method Not Allowed', [('Content-Type', 'application/json')])
            return [b'{"error":"POST required"}']
        length = int(environ.get('CONTENT_LENGTH', '0'))
        if not 0 < length <= 65536:
            raise ValueError('invalid length')
        features = json.loads(environ['wsgi.input'].read(length))['features']
        if (not isinstance(features, list) or len(features) != 2 or
                any(type(x) not in (float, int) or not math.isfinite(x) for x in features)):
            raise ValueError('two finite numeric features required')
        probability = sigmoid(1.5*features[0] - .8*features[1])
        body = {'probability': probability, 'prediction': int(probability >= .5)}
        start_response('200 OK', [('Content-Type', 'application/json')])
    except (ValueError, KeyError, TypeError, OverflowError):
        start_response('400 Bad Request', [('Content-Type', 'application/json')])
        body = {'error': 'expected JSON features with two finite numbers'}
    return [json.dumps(body).encode()]


def model_service(seed):
    del seed
    payload = json.dumps({'features': [1., 0.]}).encode()
    status = []
    body = prediction_app({'PATH_INFO': '/predict', 'REQUEST_METHOD': 'POST',
                           'CONTENT_LENGTH': str(len(payload)), 'wsgi.input': io.BytesIO(payload)},
                          lambda s, h: status.append(s))
    return {'http_status': status[0], **json.loads(b''.join(body))}


def reproduction(seed):
    train, test = tabular_data(seed, 250), tabular_data(seed+1, 150)
    full = evaluate_logistic(fit_logistic(train), test)
    ablated = evaluate_logistic(fit_logistic(train, keep_signal=False), test, keep_signal=False)
    return {'full_feature_accuracy': full, 'ablated_accuracy': ablated,
            'difference': full-ablated, 'experiment': 'synthetic ablation; not a published benchmark replication'}


PROJECTS = {'tabular': tabular, 'image-classification': image_classification,
            'text-classification': text_classification, 'time-series': time_series,
            'recommendation': recommendation, 'retrieval': retrieval,
            'small-language-model': small_language_model, 'generative': generative,
            'reinforcement-learning': reinforcement_learning, 'causal': causal,
            'model-service': model_service, 'reproduction': reproduction}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', choices=list(PROJECTS), default='tabular')
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--serve', action='store_true', help='Run the teaching API on 127.0.0.1:8000')
    args = parser.parse_args()
    if args.serve:
        from wsgiref.simple_server import make_server
        print('Local teaching API: http://127.0.0.1:8000/predict')
        with make_server('127.0.0.1', 8000, prediction_app) as server:
            server.serve_forever()
    else:
        print(json.dumps({'project': args.project, 'seed': args.seed,
                          'results': PROJECTS[args.project](args.seed)}, indent=2))
