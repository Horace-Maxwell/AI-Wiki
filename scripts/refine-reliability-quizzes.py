"""Replace generic distractors before draft freeze; preserve all prior metadata."""
from pathlib import Path
import json,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';dest=P/'draft-revisions-013h/quiz-distractors';dest.mkdir(parents=True,exist_ok=False)
def bi(en,zh):return dict(en=en,zh=zh)
def main():
 path=P/'settings-013h.json';shutil.copy2(path,dest/path.name);s=json.loads(path.read_text())
 pairs={
 'llm-hallucinations':[bi('The repeated date is true even if all samples share one source.','即使共享同一来源，重复日期也必然真实。'),bi('A document citation makes factual checking unnecessary.','附有文档引用就不必核查事实。')],
 'llm-calibration':[bi('Yes; a lower NLL necessarily identifies new mistakes.','会；NLL降低必然识别出新的错误。'),bi('Yes; every answer receives a different correctness label.','会；每个答案的正确标签都随之改变。')],
 'llm-distillation':[bi('Yes; changing KL direction expands the student architecture.','能；改变KL方向会扩大学生架构。'),bi('Yes; a teacher distribution makes student capacity irrelevant.','能；有教师分布后，学生容量就无关了。')],
 'model-merging':[bi('Yes; equal outputs imply equal weight coordinates.','一定；输出相同就意味着权重坐标相同。'),bi('Yes; parameter averaging always equals output averaging.','一定；参数平均总是等于输出平均。')],
 'reasoning-evaluation':[bi('Yes; equal accuracy uniquely identifies the wrong questions.','一定；准确率相同就能唯一确定错题。'),bi('Yes; every variant is an independent task.','一定；每个变体都是独立任务。')],
 'llm-limitations':[bi('Yes; any extra field reveals the missing target information.','一定；任何新增字段都会揭示缺失的目标信息。'),bi('Yes; longer observations guarantee higher accuracy.','一定；观测更长就保证准确率提高。')]}
 for t,d in s.items():
  d['quiz']['options']=[d['quiz']['options'][0],*pairs[t]];d['quiz']['explanation']=d['quiz']['options'][0]
  p=P/'drafts-013h'/t/'metadata.json';shutil.copy2(p,dest/(t+'.json'));m=json.loads(p.read_text());m[t]['quiz']=d['quiz'];p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
 path.write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n')
 print('Six topic-specific quiz distractor pairs; prior metadata preserved.')
if __name__=='__main__':main()
