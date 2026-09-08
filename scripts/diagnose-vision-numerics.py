"""Record production MDX outputs under explicit BLAS thread settings.

Read-only diagnostic: never changes expected values or test tolerances. The
report is fresh-only. Workers import NumPy after setting their environment.
"""
from pathlib import Path
import argparse, contextlib, hashlib, io, json, os, platform, re, subprocess, sys

ROOT = Path(__file__).resolve().parents[1]
TOPICS = ('structure-from-motion', 'super-resolution')


def worker():
    import numpy as np
    results = {}
    for topic in TOPICS:
        path = ROOT / f'src/content/articles/en/{topic}.mdx'
        raw = path.read_text()
        blocks = re.findall(r'```python\n(.*?)\n```', raw, re.S)
        if len(blocks) != 1:
            raise ValueError(f'Expected one complete Python program: {topic}')
        namespace = {'__name__': 'production_diagnostic', '__file__': str(path)}
        exec(compile(blocks[0], str(path), 'exec'), namespace)
        results[topic] = {
            'articleSHA256': hashlib.sha256(path.read_bytes()).hexdigest(),
            'output': namespace['demo'](),
        }
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        np.show_config()
    return {
        'python': sys.version, 'numpy': np.__version__,
        'platform': platform.platform(), 'machine': platform.machine(),
        'threads': {k: os.environ.get(k) for k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS')},
        'numpyConfiguration': stream.getvalue(), 'results': results,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--worker', action='store_true')
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    if args.worker:
        print(json.dumps(worker(), ensure_ascii=False, allow_nan=False))
        return
    if args.report is None or args.report.exists():
        raise ValueError('A fresh --report path is required')
    observations = []
    for threads in (1, 2, 3):
        env = dict(os.environ, OPENBLAS_NUM_THREADS=str(threads), OMP_NUM_THREADS=str(threads))
        result = subprocess.run([sys.executable, str(Path(__file__).resolve()), '--worker'],
                                cwd=ROOT, env=env, capture_output=True, text=True, check=True)
        observation = json.loads(result.stdout)
        observation['stderr'] = result.stderr
        observations.append(observation)
    report = {'scope': 'Actual production MDX outputs on this host under three thread settings; '
                       'not a reproduction of another operating system, CPU, BLAS build or CI.',
              'observations': observations}
    with args.report.open('x') as output:
        json.dump(report, output, ensure_ascii=False, indent=2, allow_nan=False)
        output.write('\n')
    print(json.dumps({'report': str(args.report), 'configurations': len(observations)}))


if __name__ == '__main__':
    main()
