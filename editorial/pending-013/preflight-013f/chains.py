"""Original finite chain model, not a prompted language model."""
import json
import numpy as np


def joint(first, conditional):
    first=np.asarray(first,dtype=float);conditional=np.asarray(conditional,dtype=float)
    if (first.ndim!=1 or conditional.ndim!=2 or conditional.shape[0]!=len(first)
        or not len(first) or not np.isfinite(first).all() or not np.isfinite(conditional).all()
        or np.any(first<0) or np.any(conditional<0) or not np.isclose(first.sum(),1)
        or not np.allclose(conditional.sum(axis=1),1)):
        raise ValueError("Normalized first-step and conditional distributions required")
    return first[:,None]*conditional


def check_trace(intermediate, answer, start=12, removed=3, price=2):
    return [intermediate==start-removed,answer==intermediate*price]


def demo():
    states=[9,8];answers=[18,16]
    first=np.array([.55,.45]);conditional=np.array([[.6,.4],[.1,.9]])
    table=joint(first,conditional)
    i=int(np.argmax(first));j=int(np.argmax(conditional[i]))
    mi,mj=np.unravel_index(np.argmax(table),table.shape)
    rows=[]
    for a,s in enumerate(states):
        for b,y in enumerate(answers):
            flags=check_trace(s,y)
            rows.append(dict(intermediate=s,answer=y,probability=float(table[a,b]),
                local_checks=flags,all_steps_correct=all(flags),final_correct=y==18))
    return dict(joint=table.tolist(),answer_marginal=table.sum(axis=0).tolist(),
        greedy_trace=[states[i],answers[j]],maximum_joint_trace=[states[mi],answers[mj]],
        modal_answer=answers[int(np.argmax(table.sum(axis=0)))],traces=rows,
        correct_answer_mass=sum(r['probability'] for r in rows if r['final_correct']),
        valid_trace_mass=sum(r['probability'] for r in rows if r['all_steps_correct']),
        invalid_but_correct_mass=sum(r['probability'] for r in rows if r['final_correct'] and not r['all_steps_correct']))


if __name__=='__main__':print(json.dumps(demo(),indent=2))
