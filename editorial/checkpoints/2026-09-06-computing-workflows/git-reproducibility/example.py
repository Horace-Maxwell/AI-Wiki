from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys


RUNNER = '''from pathlib import Path
import json
config = json.loads(Path('config.json').read_text())
data = json.loads(Path('observations.json').read_text())
print(config['factor'] * sum(data))
'''


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':')) + '\n').encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def experiment():
    executable = shutil.which('git')
    if executable is None:
        raise RuntimeError('Git must be installed and available on PATH')
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
               GIT_TERMINAL_PROMPT='0', LC_ALL='C',
               GIT_AUTHOR_DATE='2026-01-01T00:00:00+00:00',
               GIT_COMMITTER_DATE='2026-01-01T00:00:00+00:00')
    with TemporaryDirectory(prefix='aiwiki-git-example-') as name:
        root = Path(name)
        repo = root / 'repo'
        template = root / 'empty-template'
        template.mkdir()
        options = [executable, '-c', 'user.name=AI Wiki Example',
                   '-c', 'user.email=example@example.invalid',
                   '-c', 'commit.gpgsign=false', '-c', 'core.autocrlf=false',
                   '-c', 'core.excludesFile=' + os.devnull,
                   '-c', 'core.hooksPath=' + str(template)]

        def git(*args):
            return subprocess.run(options + ['-C', str(repo), *args],
                                  env=env, check=True, capture_output=True).stdout

        subprocess.run(options + ['init', '--quiet', '--initial-branch=main',
                       '--object-format=sha1', '--template=' + str(template),
                       str(repo)], env=env, check=True, capture_output=True)
        (repo / 'run.py').write_text(RUNNER)
        (repo / '.gitignore').write_text('/observations.json\n')
        (repo / 'config.json').write_bytes(encode({'factor': 1}))
        data = encode([2, 3])
        (repo / 'observations.json').write_bytes(data)
        git('add', '--', 'run.py', '.gitignore', 'config.json')
        git('commit', '--quiet', '-m', 'Record calculation and configuration')

        def record():
            names = ('run.py', 'config.json', 'observations.json')
            before = {n: (repo / n).read_bytes() for n in names}
            result = subprocess.run([sys.executable, '-I', '-B', 'run.py'],
                         cwd=repo, env=env, check=True, capture_output=True).stdout
            after = {n: (repo / n).read_bytes() for n in names}
            if before != after:
                raise RuntimeError('inputs changed while the example ran')
            return {'commit': git('rev-parse', 'HEAD').decode().strip(),
                    'status': git('status', '--porcelain=v1', '-z',
                                  '--untracked-files=all').decode(),
                    'sha256': {n: digest(b) for n, b in before.items()},
                    'result': int(result), 'python': platform.python_version(),
                    'git': git('--version').decode().strip()}

        baseline = record()
        (repo / 'config.json').write_bytes(encode({'factor': 2}))
        git('add', '--', 'config.json')
        (repo / 'config.json').write_bytes(encode({'factor': 3}))
        layers = {'head': json.loads(git('show', 'HEAD:config.json'))['factor'],
                  'index': json.loads(git('show', ':config.json'))['factor'],
                  'worktree': json.loads((repo / 'config.json').read_bytes())['factor'],
                  'staged_diff': git('diff', '--cached', '--', 'config.json').decode(),
                  'unstaged_diff': git('diff', '--', 'config.json').decode()}
        staged = record()
        git('commit', '--quiet', '-m', 'Commit the staged factor two')
        committed = record()
        committed_factor = json.loads(git('show', 'HEAD:config.json'))['factor']
        # Only this disposable repository is restored.
        git('restore', '--worktree', '--', 'config.json')
        restored = record()
        (repo / 'observations.json').write_bytes(encode([2, 4]))
        changed_data = record()
        ignored = git('check-ignore', '--', 'observations.json').decode().strip()
        (repo / 'observations.json').write_bytes(data)
        replayed = record()
        (repo / 'note.txt').write_text('An untracked note.\n')
        with_untracked = record()
        return {'layers': layers, 'committed_factor': committed_factor,
                'ignored': ignored, 'baseline': baseline, 'staged': staged,
                'committed': committed, 'restored': restored,
                'changed_data': changed_data, 'replayed': replayed,
                'with_untracked': with_untracked}


def main():
    r = experiment()
    print('HEAD / index / worktree:', r['layers']['head'],
          r['layers']['index'], r['layers']['worktree'])
    print('staged status / run:', repr(r['staged']['status']), r['staged']['result'])
    print('committed factor / worktree run:', r['committed_factor'], r['committed']['result'])
    a, b = r['restored'], r['changed_data']
    print('same commit / both clean:', a['commit'] == b['commit'],
          a['status'] == b['status'] == '')
    print('ignored-data results / hash changed:', a['result'], b['result'],
          a['sha256']['observations.json'] != b['sha256']['observations.json'])
    print('restored bytes / result:', r['replayed']['sha256'] == a['sha256'],
          r['replayed']['result'])
    print('untracked status:', repr(r['with_untracked']['status']))


if __name__ == '__main__':
    main()
