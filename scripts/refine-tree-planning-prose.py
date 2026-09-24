"""Preserve first AlphaZero inputs; clarify shared math notation before assembly."""
from pathlib import Path
import hashlib,json,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015';archive=P/'draft-revisions-015e/value-notation'
assert not archive.exists();archive.mkdir(parents=True)
changes=[]
for lang in ('zh','en'):
 f=P/'manuscript-inputs-015e'/f'alphazero.{lang}.md';old=f.read_text();new=old
 annotation=r'\quad\text{（双人零和、每步换人）}'
 assert annotation in new;new=new.replace(annotation,'')
 new=new.replace(r'b_v',r'\xi_v')
 if lang=='zh':
  a='最后一个式子中的 $\\xi_v$ 是输出 $v=\\tanh(\\xi_v)$ 的预激活标量，不是程序里单独的偏置参数名。'
  b='最后一个式子把 $v=\\tanh(\\xi_v)$ 的链式导数补上；$\\xi_v$ 是价值头的预激活标量。'
  x='一局结束后，状态 $s_t$ 的标签必须属于它的当前玩家。令 $R_i$ 为终局给予玩家 $i$ 的收益，则：'
  y='一局结束后，状态 $s_t$ 的标签必须属于它的当前玩家。令 $R_i$ 为终局给予玩家 $i$ 的收益；在每步换人的双人零和条件下：'
 else:
  a="In the last expression, $\\xi_v$ denotes the scalar preactivation in $v=\\tanh(\\xi_v)$, not the program's separately named bias parameter."
  b='The last expression includes the chain derivative of $v=\\tanh(\\xi_v)$; $\\xi_v$ is the value head’s scalar preactivation.'
  x="After a game, the target for state $s_t$ must belong to its current player. If $R_i$ is player $i$'s terminal payoff:"
  y="After a game, the target for state $s_t$ must belong to its current player. Let $R_i$ be player $i$'s terminal payoff. In a two-player zero-sum game with alternating turns:"
 assert a in new and x in new;new=new.replace(a,b).replace(x,y)
 shutil.copy2(f,archive/f.name);f.write_text(new)
 changes.append(dict(file=str(f.relative_to(R)),before=hashlib.sha256(old.encode()).hexdigest(),after=hashlib.sha256(new.encode()).hexdigest()))
(archive/'changes.json').write_text(json.dumps(changes,indent=2)+'\n')
(archive/'reason.md').write_text('Move the zero-sum/alternating condition out of the shared equation into fully localized adjacent prose. Rename value preactivation from b_v to xi_v to avoid confusion with the code bias name; derivative unchanged. Both initial inputs preserved. No assembled manuscript existed.\n')
