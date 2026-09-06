from pathlib import Path
from contextlib import redirect_stdout
from unittest.mock import patch
import hashlib,io,json,re,unittest,zlib


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'git-reproducibility.mdx').read_text()


CODE=re.search(r'```python\n(.*?)\n```',article_text('en'),re.S).group(1)
NS={'__name__':'article'};exec(CODE,NS)


def inspect_objects(repo):
    # Decode loose object and tree formats directly, without git show/ls-tree.
    def object_data(oid):
        raw=zlib.decompress((repo/'.git/objects'/oid[:2]/oid[2:]).read_bytes())
        assert hashlib.sha1(raw).hexdigest()==oid
        header,data=raw.split(b'\0',1);kind,size=header.split()
        assert len(data)==int(size)
        return kind,data
    def tree(oid):
        kind,data=object_data(oid);assert kind==b'tree';out={}
        while data:
            name,rest=data.split(b'\0',1);mode,name=name.split(b' ',1)
            oid=rest[:20].hex();data=rest[20:]
            kind,content=object_data(oid);assert kind==b'blob'
            out[name.decode()]=content
        return out
    head=(repo/'.git/refs/heads/main').read_text().strip();chain=[]
    while head:
        kind,data=object_data(head);assert kind==b'commit'
        headers=data.split(b'\n\n',1)[0].splitlines()
        tid=next(x[5:].decode() for x in headers if x.startswith(b'tree '))
        chain.append((head,tree(tid)))
        head=next((x[7:].decode() for x in headers if x.startswith(b'parent ')),None)
    return chain


class GitArticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        original_temp=NS['TemporaryDirectory'];original_run=NS['subprocess'].run
        cls.calls=[];cls.chain=None;cls.paths=[]
        class AuditedTemp:
            def __init__(self,*a,**k):self.inner=original_temp(*a,**k)
            def __enter__(self):
                self.path=self.inner.__enter__();cls.paths.append(self.path);return self.path
            def __exit__(self,*args):
                cls.chain=inspect_objects(Path(self.path)/'repo')
                return self.inner.__exit__(*args)
        def run(args,**kwargs):
            cls.calls.append((args,kwargs));return original_run(args,**kwargs)
        with patch.dict(NS['os'].environ,{'GIT_DIR':'/must-not-use-this-git-dir','GIT_WORK_TREE':'/must-not-use-this-worktree','GIT_INDEX_FILE':'/must-not-use-this-index'}),patch.dict(NS,{'TemporaryDirectory':AuditedTemp}),patch.object(NS['subprocess'],'run',run):
            cls.report=NS['experiment']()

    def test_independent_git_object_snapshots(self):
        self.assertEqual(len(self.chain),2)
        factors=[]
        for oid,files in self.chain:
            self.assertEqual(set(files),{'.gitignore','config.json','run.py'})
            self.assertEqual(files['.gitignore'],b'/observations.json\n')
            self.assertEqual(files['run.py'],NS['RUNNER'].encode())
            factors.append(json.loads(files['config.json'])['factor'])
        self.assertEqual(factors,[2,1])
        self.assertEqual(self.report['committed']['commit'],self.chain[0][0])
        self.assertEqual(self.report['baseline']['commit'],self.chain[1][0])
        self.assertTrue(all(not Path(p).exists() for p in self.paths))

    def test_three_layers_and_diff_endpoints(self):
        a=self.report['layers']
        self.assertEqual([a[k] for k in ('head','index','worktree')],[1,2,3])
        self.assertIn('-{"factor":1}',a['staged_diff']);self.assertIn('+{"factor":2}',a['staged_diff'])
        self.assertIn('-{"factor":2}',a['unstaged_diff']);self.assertIn('+{"factor":3}',a['unstaged_diff'])
        self.assertEqual(self.report['staged']['status'],'MM config.json\0')

    def test_actual_results_and_commit_scope(self):
        r=self.report
        for k,value in [('baseline',5),('staged',15),('committed',15),('restored',10),('changed_data',12),('replayed',10),('with_untracked',10)]:
            self.assertEqual(r[k]['result'],value)
        self.assertEqual(r['committed_factor'],2)
        self.assertEqual(r['committed']['status'],' M config.json\0')
        self.assertEqual(r['staged']['commit'],r['baseline']['commit'])
        self.assertNotEqual(r['committed']['commit'],r['baseline']['commit'])

    def test_ignored_data_and_literal_byte_fingerprints(self):
        r=self.report;a,b=r['restored'],r['changed_data']
        self.assertEqual(a['status'],b['status']);self.assertEqual(a['status'],'')
        self.assertEqual(a['commit'],b['commit']);self.assertEqual(r['ignored'],'observations.json')
        self.assertEqual(a['sha256']['config.json'],hashlib.sha256(b'{"factor":2}\n').hexdigest())
        self.assertEqual(a['sha256']['observations.json'],hashlib.sha256(b'[2,3]\n').hexdigest())
        self.assertEqual(b['sha256']['observations.json'],hashlib.sha256(b'[2,4]\n').hexdigest())
        self.assertEqual(a['sha256']['run.py'],b['sha256']['run.py'])
        self.assertEqual(a['sha256']['config.json'],b['sha256']['config.json'])

    def test_replay_and_untracked_note(self):
        r=self.report
        self.assertEqual(r['restored'],r['replayed'])
        self.assertEqual(r['with_untracked']['status'],'?? note.txt\0')
        self.assertEqual(r['with_untracked']['sha256'],r['replayed']['sha256'])

    def test_temp_scope_and_inherited_git_override_exclusion(self):
        for args,kw in self.calls:
            env=kw['env']
            for forbidden in ('GIT_DIR','GIT_WORK_TREE','GIT_INDEX_FILE'):self.assertNotIn(forbidden,env)
            self.assertEqual(env['GIT_CONFIG_NOSYSTEM'],'1')
            self.assertEqual(env['GIT_CONFIG_GLOBAL'],NS['os'].devnull)
            if 'init' in args:
                self.assertTrue(args[-1].startswith(self.paths[0]))
            elif '-C' in args:
                self.assertEqual(args[args.index('-C')+1],str(Path(self.paths[0])/'repo'))
            else:
                self.assertEqual(kw['cwd'],Path(self.paths[0])/'repo')
                self.assertIn('-I',args);self.assertIn('-B',args)
        self.assertTrue(self.calls)

    def test_missing_git_fails_explicitly(self):
        with patch.object(NS['shutil'],'which',return_value=None):
            with self.assertRaisesRegex(RuntimeError,'Git must be installed'):NS['experiment']()

    def test_bilingual_program_output(self):
        en,zh=article_text('en'),article_text('zh')
        self.assertEqual(CODE,re.search(r'```python\n(.*?)\n```',zh,re.S).group(1))
        out=io.StringIO()
        with redirect_stdout(out):NS['main']()
        for text in (en,zh):
            self.assertEqual(out.getvalue(),re.search(r'```text\n(.*?)\n```',text,re.S).group(1)+'\n')
            self.assertEqual(re.findall(r'<h2 id="(.*?)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('<details>'),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',en,re.S),re.findall(r'\$\$(.*?)\$\$',zh,re.S))


if __name__=='__main__':unittest.main()
