from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import multiprocessing
import os


def task_sum(task):
    identity, n = task
    if n < 0:
        raise ValueError('a sum task requires a nonnegative bound')
    return {'id': identity, 'sum': sum(i*i for i in range(n)), 'pid': os.getpid()}


def run_jobs(jobs, workers=2):
    if type(workers) is not int or not 1 <= workers <= 4:
        raise ValueError('request one to four workers')
    if type(jobs) not in (list, tuple) or len(jobs) > 12:
        raise ValueError('provide at most twelve jobs')
    prepared = []
    identities = set()
    for job in jobs:
        if type(job) not in (tuple, list) or len(job) != 2:
            raise ValueError('each job is an identity/bound pair')
        identity, n = job
        if type(identity) is not str or not 1 <= len(identity) <= 40 or identity in identities:
            raise ValueError('unique nonempty text identities required')
        if type(n) is not int or not -100 <= n <= 200000:
            raise ValueError('integer bound outside teaching resource limits')
        identities.add(identity)
        prepared.append((identity,n))
    if not prepared:
        return []
    results = [None] * len(prepared)
    with ProcessPoolExecutor(max_workers=workers,
                             mp_context=multiprocessing.get_context('spawn')) as pool:
        positions = {pool.submit(task_sum, job): i for i,job in enumerate(prepared)}
        try:
            for future in as_completed(positions):
                results[positions[future]] = future.result()
        except Exception:
            for future in positions:
                future.cancel()  # Running tasks need not be cancelled.
            raise
    return results


def main():
    jobs = [('empty',0),('one',1),('two',2),('a',100000),('b',150000),('c',200000)]
    results = run_jobs(jobs)
    report = {'workers_requested':2,
              'workers_observed':len({r['pid'] for r in results}),
              'all_outside_parent':all(r['pid'] != os.getpid() for r in results),
              'ordered_ids':[r['id'] for r in results],
              'sums':[r['sum'] for r in results]}
    try:
        run_jobs([('bad',-1)])
    except ValueError as error:
        report['worker_failure'] = str(error)
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
