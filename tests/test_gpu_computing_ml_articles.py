from pathlib import Path
import base64,json,re,subprocess,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'gpu-computing.mdx').read_text()
def program():return re.search(r'```javascript\n(.*?)\n```',article_text('en'),re.S)[1]


class GpuArticles(unittest.TestCase):
    def node(self,body):
        encoded=base64.b64encode(program().encode()).decode()
        script="import {multiplyCPU,multiplyGPU} from 'data:text/javascript;base64,"+encoded+"';\n"+body
        return json.loads(subprocess.check_output(['node','--input-type=module','-e',script],text=True,timeout=10))
    def test_known_products(self):
        result=self.node('''const identity=[[1,0,0],[0,1,0],[0,0,1]];
const b=[[2,-3],[4,5],[-1,6]];
console.log(JSON.stringify([
multiplyCPU([[1,2,3],[4,5,6]],[[1,0],[0,1],[1,1]]),
multiplyCPU(identity,b),
multiplyCPU(Array.from({length:2},()=>Array(32).fill(8)),Array.from({length:32},()=>Array(3).fill(8)))
]));''')
        self.assertEqual(result,[[[4,5],[10,11]],[[2,-3],[4,5],[-1,6]],[[2048]*3]*2])
    def test_dense_shape_and_value_contract(self):
        result=self.node('''const invalid=[[],[,[1]],[[,]],[[1],[1,2]],[[9]],[[NaN]],[[.5]],[[true]],Array.from({length:33},()=>[1])];
const rejected=invalid.map(a=>{try{multiplyCPU(a,[[1]]);return false}catch{return true}});
try{multiplyCPU([[1,2]],[[1]]);rejected.push(false)}catch{rejected.push(true)}
console.log(JSON.stringify(rejected));''')
        self.assertEqual(result,[True]*10)
    def test_bilingual_program_formulas_and_answers(self):
        texts=[article_text(l) for l in ('en','zh')]
        for s in texts:
            self.assertEqual(re.search(r'```javascript\n(.*?)\n```',s,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',s),['intuition','theory','implementation','limitations','exercises','research'])
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',texts[0],re.S),re.findall(r'\$\$(.*?)\$\$',texts[1],re.S))
        self.assertEqual(texts[0].count('<strong>Answer:</strong>'),4);self.assertEqual(texts[1].count('<strong>答案：</strong>'),4)


if __name__=='__main__':unittest.main()
