from hashlib import sha256
import platform
import random


PROTOCOL = b'aiwiki-rng-v1\x00'


def task_stream(master_seed, stage, task_id):
    if type(master_seed) is not int or not 0 <= master_seed < 2**128:
        raise ValueError('master_seed must be an integer in [0, 2**128)')
    fields = []
    for value in (stage, task_id):
        if type(value) is not str or not value:
            raise ValueError('stage and task ID must be nonempty strings')
        try:
            fields.append(value.encode('utf-8'))
        except UnicodeEncodeError as exc:
            raise ValueError('stage and task ID must be valid UTF-8 text') from exc
    payload = PROTOCOL + master_seed.to_bytes(16, 'big')
    for field in fields:
        payload += len(field).to_bytes(8, 'big') + field
    digest = sha256(payload).digest()
    return random.Random(int.from_bytes(digest, 'big'))


def draw_batch(rng, count):
    if type(rng) is not random.Random:
        raise ValueError('use a plain random.Random instance')
    if type(count) is not int or count < 0:
        raise ValueError('count must be a nonnegative integer, not bool')
    return tuple(rng.random() for _ in range(count))


def checkpoint(rng):
    if type(rng) is not random.Random:
        raise ValueError('use a plain random.Random instance')
    return {'schema': 1, 'implementation': platform.python_implementation(),
            'python': platform.python_version(), 'state': rng.getstate()}


def resume(saved):
    # Trusted, unmodified checkpoint from this API in a compatible environment.
    if type(saved) is not dict or set(saved) != {'schema', 'implementation', 'python', 'state'}:
        raise ValueError('invalid checkpoint envelope')
    if type(saved['schema']) is not int or saved['schema'] != 1:
        raise ValueError('unknown checkpoint schema')
    if (saved['implementation'] != platform.python_implementation()
            or saved['python'] != platform.python_version()):
        raise ValueError('checkpoint interpreter/version differs')
    rng = random.Random(0)
    rng.setstate(saved['state'])
    return rng


def main():
    rng = task_stream(2026, 'augment/epoch-1', 'tile-7')
    prefix = draw_batch(rng, 2)
    saved = checkpoint(rng)
    suffix = draw_batch(rng, 3)
    print('prefix', [round(x, 6) for x in prefix])
    print('resume suffix', draw_batch(resume(saved), 3) == suffix)
    fresh = task_stream(2026, 'augment/epoch-1', 'tile-7')
    print('reseed restarts', draw_batch(fresh, 2) == prefix)
    ids = ('tile-7', 'tile-8', 'tile-9')
    first = {key: draw_batch(task_stream(2026, 'augment/epoch-1', key), 2) for key in ids}
    reversed_order = {key: draw_batch(task_stream(2026, 'augment/epoch-1', key), 2) for key in reversed(ids)}
    print('task order invariant', first == reversed_order)
    shared = random.Random(31)
    ordered = {key: draw_batch(shared, 2) for key in ids}
    shared = random.Random(31)
    reordered = {key: draw_batch(shared, 2) for key in reversed(ids)}
    print('shared order invariant', ordered == reordered)
    unchanged = task_stream(2026, 'augment/epoch-1', 'tile-7')
    perturbed = task_stream(2026, 'augment/epoch-1', 'tile-7')
    perturbed.random()
    print('extra draw preserves sequence', draw_batch(unchanged, 3) == draw_batch(perturbed, 3))
    gaussian = task_stream(2026, 'noise', 'tile-7')
    gaussian.gauss(0, 1)
    saved_gaussian = checkpoint(gaussian)
    print('Gaussian cache resumes', gaussian.gauss(0, 1) == resume(saved_gaussian).gauss(0, 1))


if __name__ == '__main__':
    main()
