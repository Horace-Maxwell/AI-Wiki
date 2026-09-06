from importlib import metadata
from pathlib import Path
from tempfile import TemporaryDirectory
import copy
import json
import platform
import subprocess
import sys
import venv


EXPECTED = {
    'implementation': 'CPython', 'python': '3.12.4',
    'packages': {'numpy': '1.26.4', 'pandas': '2.2.3',
                 'python-dateutil': '2.9.0.post0', 'pytz': '2026.2',
                 'six': '1.16.0', 'tzdata': '2024.1'},
}


def observe():
    packages = {}
    for name in EXPECTED['packages']:
        try:
            packages[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            packages[name] = None
    return {'implementation': platform.python_implementation(),
            'python': platform.python_version(), 'packages': packages,
            'executable': sys.executable, 'prefix': sys.prefix,
            'base_prefix': sys.base_prefix,
            'system': platform.system(), 'machine': platform.machine()}


def audit(observed):
    # Expects an unmodified observe() result or the same declared schema.
    fields = ('implementation', 'python')
    differences = []
    for field in fields:
        actual = observed[field]
        if actual != EXPECTED[field]:
            differences.append((field, EXPECTED[field], actual))
    for name, wanted in sorted(EXPECTED['packages'].items()):
        actual = observed['packages'].get(name)
        if actual != wanted:
            differences.append((name, wanted, actual))
    return {'matches_reference': not differences,
            'differences': differences,
            'uses_venv': observed['prefix'] != observed['base_prefix']}


def fresh_venv_probe():
    # Create an empty environment, without pip or package downloads.
    probe = '''import json, platform, sys
from importlib import metadata
packages = {}
for name in ('numpy', 'pandas'):
    try:
        packages[name] = metadata.version(name)
    except metadata.PackageNotFoundError:
        packages[name] = None
print(json.dumps({'python': platform.python_version(),
                  'uses_venv': sys.prefix != sys.base_prefix,
                  'packages': packages}))
'''
    with TemporaryDirectory(prefix='aiwiki-env-example-') as name:
        location = Path(name) / 'empty'
        venv.EnvBuilder(system_site_packages=False, with_pip=False).create(location)
        executable = location / ('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')
        completed = subprocess.run([str(executable), '-I', '-B', '-c', probe],
                                   check=True, capture_output=True, text=True)
        return json.loads(completed.stdout)


def smoke():
    # A real workload, deliberately separate from distribution metadata checks.
    import numpy as np
    import pandas as pd
    matrix = np.array([[2.0, 1.0], [1.0, 2.0]])
    target = np.array([3.0, 3.0])
    solution = np.linalg.solve(matrix, target)
    residual = float(np.max(np.abs(matrix @ solution - target)))
    values = pd.Series(pd.array([0, None, 6], dtype='Int64'))
    subtotal = int(values.sum(min_count=1))
    return {'solution': solution.tolist(), 'residual': residual,
            'known': int(values.count()), 'subtotal': subtotal,
            'passes': residual <= 1e-12 and subtotal == 6 and values.count() == 2}


def main():
    actual = observe()
    actual_audit = audit(actual)
    empty = fresh_venv_probe()
    result = smoke()
    # Synthetic reports demonstrate diagnostics; they are not live observations.
    reference = {'implementation': 'CPython', 'python': '3.12.4',
                 'packages': dict(EXPECTED['packages']),
                 'prefix': '/example/venv', 'base_prefix': '/example/base'}
    changed = copy.deepcopy(reference)
    changed['python'] = '3.12.5'
    changed['packages']['numpy'] = None
    print('recorded package names:', sorted(actual['packages']))
    print('fresh venv / same Python:', empty['uses_venv'], empty['python'] == actual['python'])
    print('fresh venv packages:', empty['packages'])
    print('workload / known / subtotal:', result['passes'], result['known'], result['subtotal'])
    print('synthetic reference:', audit(reference)['matches_reference'])
    print('synthetic differences:', audit(changed)['differences'])
    # Return actual host-specific evidence without making it portable stdout.
    return {'observed': actual, 'audit': actual_audit, 'empty': empty, 'smoke': result}


if __name__ == '__main__':
    main()
