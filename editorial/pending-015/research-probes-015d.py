"""Original exact small calculations for model error and planning; not a training benchmark."""
from fractions import Fraction as F
import json,math


def main():
 gamma,p=F(99,100),F(99,100)
 true_value=1/(1-gamma*p);model_value=1/(1-gamma)
 l1=2*(1-p);bound=gamma*l1/(1-gamma)**2
 partial=sum(float(gamma*p)**t for t in range(20000))
 assert math.isclose(partial,float(true_value),rel_tol=1e-12)
 assert 0<model_value-true_value<=bound
 # A dataset visiting only action0 cannot reject a wrong optimistic prediction for action1.
 observed=[(0,F(1,2))]*20
 model_rewards=[F(1,2),F(1)];true_rewards=[F(1,2),F(0)]
 observed_mse=sum((model_rewards[a]-r)**2 for a,r in observed)/len(observed)
 selected=max(range(2),key=model_rewards.__getitem__)
 assert observed_mse==0 and true_rewards[selected]<max(true_rewards)
 # State-then-action sampling differs from uniform sampling of observed pairs.
 nested=[F(1,4),F(1,4),F(1,2)];uniform=[F(1,3)]*3
 assert sum(nested)==sum(uniform)==1 and nested!=uniform
 # Three actual transitions discover a chain; two backward model backups propagate value.
 model={0:(1,F(0),False),1:(2,F(0),False),2:(3,F(1),True)}
 q=[F(0),F(0),F(0),F(99)]
 def backup(s):
  ns,r,terminal=model[s];q[s]=r if terminal else F(9,10)*q[ns]+r
 for s in (0,1,2):backup(s)
 after_real=q[:3]
 for s in (1,0):backup(s)
 assert after_real==[0,0,1] and q[:3]==[F(81,100),F(9,10),F(1)]
 out={'scope':'Four original finite calculations; ordered planning probe is not a random Dyna training run.',
 'model_error':{'gamma':str(gamma),'true_survival':str(p),'true_value':str(true_value),'model_value':str(model_value),'gap':str(model_value-true_value),'uniform_L1_error':str(l1),'generic_bound':str(bound),'independent_finite_sum':partial,'survival_gap_h20':float(1-p**20),'survival_gap_h100':float(1-p**100)},
 'coverage':{'observed_MSE':str(observed_mse),'optimistic_unobserved_action':selected,'actual_selected_reward':str(true_rewards[selected]),'actual_best_reward':str(max(true_rewards))},
 'sampling':{'state_then_action':[str(x) for x in nested],'uniform_pairs':[str(x) for x in uniform]},
 'planning':{'real_transitions':3,'ordered_model_backups':2,'after_real':[str(x) for x in after_real],'after_planning':[str(x) for x in q[:3]],'unused_terminal_Q':str(q[3])}}
 print(json.dumps(out,indent=2))

if __name__=='__main__':main()
