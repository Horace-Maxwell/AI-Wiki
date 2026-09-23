"""Prepare two fresh 014f contracts; scoped source reading, no publication."""
import json
from pathlib import Path
import subprocess

R = Path(__file__).resolve().parents[1]
P = R/'editorial/pending-014'


def bi(en, zh):
    return dict(en=en, zh=zh)


def main():
    target = P/'settings-014f.json'
    assert not target.exists()
    specs = [
        ('iir-evaluation-chapter-2009', 'Introduction to Information Retrieval — Chapter 8, April 2009 online draft', 'Christopher D. Manning; Prabhakar Raghavan; Hinrich Schütze', 'https://nlp.stanford.edu/IR-book/pdf/08eval.pdf', 'book', 2009,
         bi('Read physical PDF1 opening and PDF2–3,9–10,13 text; viewed PDF13. Information needs, collection separation, AP/MAP and exponential-gain nDCG. No whole-book review or reuse of exercises.', '读物理PDF1开头及2—3、9—10、13页文本，实看13页。信息需求、开发/测试分离、AP/MAP和指数增益nDCG；未通读全书或复用习题。')),
        ('jarvelin-kekalainen-rn2002-2', 'Cumulated gain-based indicators of IR performance — Research Notes RN 2002·2', 'Kalervo Järvelin; Jaana Kekäläinen', 'https://trepo.tuni.fi/bitstream/handle/10024/65718/cumulated_gain_based_indicators_2002.pdf?sequence=1', 'paper', 2002,
         bi('Read PDF1 identity and PDF6–10 text; viewed PDF6. Original rank-log discount, recall-base ideal and normalization. This is the Tampere research note, not a claim to have read the differently titled ACM journal article; no numerical benchmark reproduction.', '读PDF1身份及6—10页文本，实看6页。原始位置对数折扣、由相关文档基数构造理想排序及归一化。此为坦佩雷研究简报，不冒充读过题名不同的ACM期刊版；未复现基准。')),
        ('trec2024-overview-judgments', 'Overview of TREC 2024 — sections 2.1.3 and 2.2', 'Ian Soboroff; Hoa Dang; George Awad', 'https://trec.nist.gov/pubs/trec33/papers/overview_33.pdf', 'paper', None,
         bi('Read PDF1 opening and PDF4–5 text: judgment scales, pooling, unjudged assumptions and query weighting. Title/meeting year is 2024; publication year not independently established. No cited secondary empirical result treated as directly checked.', '读PDF1开头及4—5页文本：标注等级、池化、未标注假设与查询权重。题名/会议年份为2024，未独立确认出版年；未把转引实验结果当作已直接核查。')),
        ('trec-historical-relevance-judgments', 'Relevance Judgments — historical TREC data guidance', 'National Institute of Standards and Technology', 'https://trec.nist.gov/data/reljudge_eng.html', 'documentation', None,
         bi('Read the complete short page, including binary working criterion, pooling, collection matching and creation date 1 August 2000. This historical ad hoc guidance is not a universal description of every TREC track.', '读完整短页，包括二元工作准则、池化、语料匹配及创建日期2000年8月1日。这是历史临时查询检索说明，不泛指所有TREC赛道。')),
        ('trec-eval-recip-rank-ba38899', 'trec_eval reciprocal rank — fixed source file', 'Chris Buckley; NIST trec_eval contributors', 'https://github.com/usnistgov/trec_eval/blob/ba38899cbd4de0fb699b47f39b64ef1c107e4a5c/m_recip_rank.c', 'project', None,
         bi('Read the complete short metric file at ba38899cbd4de0fb699b47f39b64ef1c107e4a5c: first relevant result and reciprocal position. Read repository README opening 150 lines and complete LICENSE.md. File header retains a noncommercial notice while root license differs; linked only, no code copied or executed.', '读固定提交ba38899cbd4de0fb699b47f39b64ef1c107e4a5c完整短指标文件：首个相关结果及其位置倒数。另读README前150行和完整LICENSE.md。文件头保留非商业声明，与根许可不同；仅链接，未复制或执行源码。')),
    ]
    old = json.loads(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(JSON.stringify(sources))"],cwd=R,text=True))
    sources = {}
    for key,title,authors,url,kind,year,note in specs:
        assert not any(s['id']==key or s['url']==url for s in old), key
        sources[key] = dict(id=key,title=title,authors=authors,url=url,kind=kind,accessed='2026-09-23',note=note)
        if year is not None: sources[key]['year']=year
    settings = {
        'retrieval-metrics': dict(module='metrics',testClass='RetrievalMetrics',kind='concept',formulas=7,level='intermediate',
            title=bi('Retrieval metrics: which ranking deserves the higher score?', '检索指标：哪份排序应该得高分？'),
            description=bi('Calculate precision, recall, AP, reciprocal rank and nDCG, then expose the conventions hidden by an average.', '计算精确率、召回率、AP、倒数排名和nDCG，检查平均分背后隐藏的约定。'),
            prerequisites=['information-retrieval','precision-recall'],related=['search-relevance-judgments','ranking-objectives'],
            aliases=['retrieval metrics','检索评价指标','MAP','MRR','nDCG'],
            objectives=[bi('Compute ranked metrics from an explicit judgment table and explain their denominators.', '从明确的判断表计算排序指标，并解释各自分母。'),bi('Compare gain conventions, query weights, missing judgments and zero-relevance policies without changing the question silently.', '比较增益约定、查询权重、缺失判断和零相关项策略，明确说明评估问题的变化。')],
            sources=[sources[s] for s in ['iir-evaluation-chapter-2009','jarvelin-kekalainen-rn2002-2','trec-eval-recip-rank-ba38899']],
            quiz=dict(question=bi('Two known relevant documents exist, but only one is returned at rank 1. What is AP under the full relevant-count denominator?', '已知两篇相关文档，只在第一位返回其中一篇。按全部已知相关项作分母，AP是多少？'),options=[bi('0.5: the unretrieved relevant document contributes zero.', '0.5：未返回的相关文档贡献为零。'),bi('1: average only over returned relevant documents.', '1：只对返回的相关文档求平均。'),bi('Undefined: every relevant document must be returned.', '未定义：必须返回全部相关文档。')],answer=0,explanation=bi('The numerator is precision at rank 1, which is 1; the denominator remains 2.', '分子为第一位的精确率1，分母仍为2。'))),
        'search-relevance-judgments': dict(module='judgments',testClass='RelevanceJudgments',kind='concept',formulas=4,level='intermediate',
            title=bi('Relevance judgments: who gets to label the search results?', '相关性标注：谁来判断搜索结果有用？'),
            description=bi('Design a relevance rubric, build a pool and trace how missing labels and disagreements affect evaluation.', '设计相关性准则，构建候选池，追踪缺失标签和分歧怎样影响评估。'),
            prerequisites=['information-retrieval','retrieval-metrics'],related=['human-evaluation','data-annotation'],
            aliases=['relevance judgments','qrels','搜索相关性标注','相关性判断'],
            objectives=[bi('Specify the information need, assessment unit and grading rubric before collecting labels.', '收集标签前明确需求、标注单位与分级准则。'),bi('Measure judged coverage and paired agreement, and audit pooling and adjudication without turning unknown into false.', '测量标注覆盖与配对一致率，审计池化和仲裁，不把未知当成事实上的不相关。')],
            sources=[sources[s] for s in ['iir-evaluation-chapter-2009','trec2024-overview-judgments','trec-historical-relevance-judgments']],
            quiz=dict(question=bi('A new system retrieves documents outside the judgment pool. What does their missing label establish?', '新系统返回的文档不在标注池里。缺失标签能说明什么？'),options=[bi('Only that this evaluation has not judged them; irrelevance remains unestablished.', '只能说明本次评估尚未判断它们，不能确定不相关。'),bi('They are known irrelevant.', '它们已知不相关。'),bi('They must all be relevant because they are new.', '因为是新文档，所以一定全部相关。')],answer=0,explanation=bi('Scoring an unknown as zero is an evaluation convention, not a factual relevance judgment.', '按零计分是评估约定，不是事实上的相关性判断。'))),
    }
    ids={line.split('|')[0] for line in (R/'src/data/catalogue.txt').read_text().splitlines() if '|' in line}
    for topic,row in settings.items():
        assert set([topic,*row['prerequisites'],*row['related']])<=ids, topic
        assert len(row['objectives'])>=2
        assert len({s.lower() for s in row['aliases']})==len(row['aliases'])
    with target.open('x') as f:json.dump(settings,f,ensure_ascii=False,indent=2);f.write('\n')
    for topic in settings:(P/'drafts-014f'/topic).mkdir(parents=True,exist_ok=True)
    print('2 contracts, 5 scoped source candidates; no publication.')


if __name__=='__main__':main()
