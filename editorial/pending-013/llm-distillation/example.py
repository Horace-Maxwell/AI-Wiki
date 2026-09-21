"""Exact sequence KL for an under-capacity two-token student; not MiniLLM training."""
import itertools,json,math
import numpy as np

STATES=np.array(list(itertools.product([0,1],repeat=2)))
TEACHER=np.array([.49,.01,.01,.49])


def distribution(theta):
    if isinstance(theta,bool) or not np.isscalar(theta) or not math.isfinite(theta) or abs(theta)>20:raise ValueError('finite scalar logit in[-20,20] required')
    p=1/(1+math.exp(-theta));ones=STATES.sum(axis=1);q=p**ones*(1-p)**(2-ones)
    return p,q


def objective(theta,direction,teacher=TEACHER):
    teacher=np.asarray(teacher,dtype=float)
    if teacher.shape!=(4,) or not np.isfinite(teacher).all() or np.any(teacher<=0) or not np.isclose(teacher.sum(),1):raise ValueError('positive normalized four-sequence teacher required')
    p,q=distribution(theta);score=STATES.sum(axis=1)-2*p
    if direction=='forward':return float(teacher@np.log(teacher/q)),float(-teacher@score)
    if direction=='reverse':
        ratio=np.log(q/teacher);return float(q@ratio),float((q*ratio)@score)
    raise ValueError('direction must be forward or reverse')


def train(direction,start,steps=2000,rate=.2):
    distribution(start)
    if type(steps) is not int or not 1<=steps<=10000 or not math.isfinite(rate) or not 0<rate<=1:raise ValueError('bounded steps and learning rate required')
    theta=float(start);history=[]
    for i in range(steps):
        loss,grad=objective(theta,direction)
        if i%100==0:history.append(dict(step=i,loss=loss))
        theta=float(np.clip(theta-rate*grad,-12,12))
    p,q=distribution(theta);loss,grad=objective(theta,direction);history.append(dict(step=steps,loss=loss))
    return dict(theta=theta,token_one=p,sequences=q.tolist(),forward_kl=objective(theta,'forward')[0],reverse_kl=objective(theta,'reverse')[0],off_mode_mass=float(q[1]+q[2]),gradient=grad,history=history)


def demo():
    runs={'forward':train('forward',2),'reverse_left':train('reverse',-2),'reverse_right':train('reverse',2),'reverse_symmetric':train('reverse',0)}
    grid=np.linspace(-5,5,101);curve=[dict(theta=float(t),forward=objective(t,'forward')[0],reverse=objective(t,'reverse')[0]) for t in grid]
    return dict(states=STATES.tolist(),teacher=TEACHER.tolist(),teacher_first_one=.5,teacher_next_one_given_zero=.02,teacher_next_one_given_one=.98,runs=runs,objective_curve=curve)

if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
