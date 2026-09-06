from collections import Counter
import cProfile
import json
import platform
import pstats
import timeit
import tracemalloc


def prepare(rows, queries):
    for name, values, limit in [('rows', rows, 5000), ('queries', queries, 200)]:
        if type(values) not in (list, tuple) or len(values) > limit:
            raise ValueError(name + ' exceeds the list/tuple contract')
        if any(type(v) is not int or not 0 <= v <= 1000 for v in values):
            raise ValueError('integer event IDs in [0,1000] required')
    return tuple(rows), tuple(queries)


def scan_one(rows, key):
    total = 0
    for value in rows:
        if value == key:
            total += 1
    return total


def scan(rows, queries):
    return [scan_one(rows, key) for key in queries]


def query_index(index, queries):
    return [index.get(key, 0) for key in queries]


def build_and_query(rows, queries):
    return query_index(Counter(rows), queries)


def traced_peak(work):
    if tracemalloc.is_tracing():
        raise RuntimeError('use this probe without another active allocation trace')
    tracemalloc.start(1)
    try:
        baseline, _ = tracemalloc.get_traced_memory()
        result = work()  # Keep the returned list alive during measurement.
        current, peak = tracemalloc.get_traced_memory()
        return result, {'retained_bytes': current-baseline, 'peak_bytes': peak-baseline}
    finally:
        tracemalloc.stop()


def experiment(rows, queries):
    rows, queries = prepare(rows, queries)
    expected = scan(rows, queries)
    index = Counter(rows)
    if build_and_query(rows, queries) != expected or query_index(index, queries) != expected:
        raise AssertionError('implementations disagree')
    profiler = cProfile.Profile()
    profiled_result = profiler.runcall(scan, rows, queries)
    stats = pstats.Stats(profiler).stats
    calls = sum(value[1] for key, value in stats.items() if key[2] == 'scan_one')
    timing = {}
    methods = {'scan': lambda: scan(rows, queries),
               'build_and_query': lambda: build_and_query(rows, queries),
               'query_existing_index': lambda: query_index(index, queries)}
    for name, work in methods.items():
        samples = timeit.Timer(work).repeat(repeat=3, number=1)
        timing[name] = {'seconds': samples, 'minimum': min(samples)}
    memory = {}
    for name in ('scan', 'build_and_query'):
        result, memory[name] = traced_peak(methods[name])
        if result != expected:
            raise AssertionError('allocation probe changed the answer')
    return {'python': platform.python_version(), 'implementation': platform.python_implementation(),
            'rows': len(rows), 'queries': len(queries), 'result_sum': sum(expected),
            'results_equal': profiled_result == expected, 'scan_one_calls': calls,
            'timing': timing, 'traced_memory': memory}


if __name__ == '__main__':
    events = tuple(i % 50 for i in range(1000))
    queries = tuple(i % 60 for i in range(120))
    print(json.dumps(experiment(events, queries), indent=2, sort_keys=True))
