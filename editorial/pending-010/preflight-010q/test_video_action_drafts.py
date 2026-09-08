"""Execute numerical suites against the code in both complete bilingual drafts."""
from pathlib import Path
import json,re,types,unittest
import numpy as np
import test_video_time as video_checks
import test_action_model as action_checks

ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'editorial/pending-010'
CONFIG={'video-understanding':('video_time.py',14),'action-recognition':('action_model.py',13)}


def article(topic,locale):return (BASE/topic/f'{locale}.mdx').read_text()
def blocks(text,kind):return re.findall(r'```'+kind+r'\n(.*?)\n```',text,re.S)


APIS={}
for topic in CONFIG:
    api={'__name__':'draft_example'}
    exec(blocks(article(topic,'en'),'python')[0],api)
    APIS[topic]=api
video_checks.m=types.SimpleNamespace(**APIS['video-understanding'])
action_checks.m=types.SimpleNamespace(**APIS['action-recognition'])


class DraftChecks(unittest.TestCase):
    def compare(self,a,b):
        if isinstance(a,dict):
            self.assertEqual(a.keys(),b.keys())
            for key in a:self.compare(a[key],b[key])
        elif isinstance(a,list):
            self.assertEqual(len(a),len(b))
            for x,y in zip(a,b):self.compare(x,y)
        elif a is None or isinstance(a,(str,bool)):
            self.assertEqual(a,b)
        else:np.testing.assert_allclose(a,b,rtol=1e-12,atol=1e-12)

    def bilingual(self,topic):
        en,zh=article(topic,'en'),article(topic,'zh')
        for language in ['python','text']:
            self.assertEqual(len(blocks(en,language)),1)
            self.assertEqual(blocks(en,language),blocks(zh,language))
        for pattern in [r'\$\$(.*?)\$\$',r'^\[([a-z0-9-]+)\]: (https://\S+)$',r'\]\[([a-z0-9-]+)\]']:
            self.assertEqual(re.findall(pattern,en,re.S|re.M),re.findall(pattern,zh,re.S|re.M))
        for text in [en,zh]:
            self.assertEqual(re.findall(r'<h2 id="([a-z0-9-]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'\$\$(.*?)\$\$',text,re.S)),8)
            exercises=text.split('<h2 id="exercises">')[1].split('<h2 id="research">')[0]
            self.assertEqual(len(re.findall(r'^### ',exercises,re.M)),4)
            self.assertEqual(exercises.count('<strong>'),4)
            refs=dict(re.findall(r'^\[([a-z0-9-]+)\]: (https://\S+)$',text,re.M))
            self.assertEqual(len(refs),CONFIG[topic][1])
            prose=re.sub(r'```.*?```','',text,flags=re.S)
            self.assertTrue(set(re.findall(r'\]\[([a-z0-9-]+)\]',prose)) <= refs.keys())
            self.assertNotIn('@@',text)

    def output(self,topic):
        text=article(topic,'en');actual=APIS[topic]['demo']()
        if topic=='action-recognition':actual={k:v for k,v in actual.items() if not k.endswith('_pixels')}
        self.compare(json.loads(blocks(text,'text')[0]),actual)
        self.assertEqual(blocks(text,'python')[0],(Path(__file__).parent/CONFIG[topic][0]).read_text().rstrip())

    def metadata(self,topic):
        data=json.loads((BASE/topic/'metadata.json').read_text())[topic]
        catalogue={row.split('|')[0] for row in (ROOT/'src/data/catalogue.txt').read_text().splitlines() if '|' in row}
        self.assertTrue(set(data['prerequisites']+data['related']) <= catalogue)
        sources={s['id']:s for s in data['sources']}
        self.assertEqual(len(sources),CONFIG[topic][1])
        self.assertEqual({c['source'] for c in data['sourceChecks']},sources.keys())
        for locale in ['en','zh']:
            header=json.loads(article(topic,locale).split('---',2)[1])
            self.assertEqual(header['topic'],topic);self.assertEqual(header['locale'],locale)
            self.assertEqual(header['review'],'written')
            self.assertEqual(set(header['sources']),sources.keys())
        self.assertEqual(data['quiz']['answer'],0)
        registry=json.loads((BASE/'video-action-source-registry.json').read_text())
        registry_by_id={s['id']:s for s in registry.values()}
        for sid,s in sources.items():self.assertEqual(s,registry_by_id[sid])
        for row in data['timeline']:
            self.assertTrue(set(row[6]) <= catalogue)
            self.assertTrue(set(row[7]) <= sources.keys())

    def test_video_bilingual(self):self.bilingual('video-understanding')
    def test_action_bilingual(self):self.bilingual('action-recognition')
    def test_video_actual_output(self):self.output('video-understanding')
    def test_action_actual_output(self):self.output('action-recognition')
    def test_video_metadata(self):self.metadata('video-understanding')
    def test_action_metadata(self):self.metadata('action-recognition')

    def test_shared_sources_and_events_are_unique(self):
        sources={};events=[]
        for topic in CONFIG:
            data=json.loads((BASE/topic/'metadata.json').read_text())[topic]
            for source in data['sources']:
                if source['id'] in sources:self.assertEqual(source,sources[source['id']])
                sources[source['id']]=source
            events+=data['timeline']
        self.assertEqual(len(sources),25)
        self.assertEqual(len(events),11)
        self.assertEqual(len({r[1] for r in events}),11)


def load_tests(loader,tests,pattern):
    return unittest.TestSuite([loader.loadTestsFromTestCase(video_checks.VideoTimeChecks),
                              loader.loadTestsFromTestCase(action_checks.ActionModelChecks),
                              loader.loadTestsFromTestCase(DraftChecks)])


if __name__=='__main__':unittest.main()
