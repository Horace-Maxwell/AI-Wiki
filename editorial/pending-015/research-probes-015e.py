"""Original arithmetic probes, not execution of any upstream implementation."""
import json
import math

report={}
# A zero-count UCT edge is forced first; prior-weighted PUCT need not do that.
parent=100
uct=[.7+math.sqrt(2*math.log(parent)/99),float('inf')]
puct=[.7+1.25*.99*math.sqrt(parent)/100,1.25*.01*math.sqrt(parent)]
assert uct[1]>uct[0] and puct[0]>puct[1]
report['unvisited']={'uct_first_score':uct[0],'uct_unvisited':'positive infinity','puct_scores':puct,'scope':'Explicit textbook-style UCT convention versus fixed-c PUCT; not a theorem about every variant.'}
# A root player must account for the opponent's choice, not maximize twice.
leaves=[[1,-1],[0,0]]
correct=[min(x) for x in leaves];wrong=[max(x) for x in leaves]
assert max(range(2),key=correct.__getitem__)==1
assert max(range(2),key=wrong.__getitem__)==0
report['opponent']={'minimax_root_actions':correct,'cooperative_opponent_error':wrong,'leaf_current_player_value':.8,'backed_up_current_player_values':[-.8,.8]}
# Root count-temperature targets and cross-entropy derivatives.
counts=[30,10]
policies=[]
for temperature in (1,.5):
 w=[n**(1/temperature) for n in counts];policies.append([x/sum(w) for x in w])
assert policies==[[.75,.25],[.9,.1]]
def ce(logit):
 p=1/(1+math.exp(-logit));return -.75*math.log(p)-.25*math.log(1-p)
eps=1e-6;derivative=(ce(eps)-ce(-eps))/(2*eps)
assert abs(derivative-(-.25))<1e-9
report['count_targets']={'tau_1':policies[0],'tau_half':policies[1],'policy_logit_gradient_at_zero':derivative,'value_gradient_v_point_two_target_one':2*(.2-1)}
# Distinguish child-state continuation values from incoming edge returns.
r=[2.,3.];gamma=.9;value=4.;edges=[]
for reward in reversed(r):
 value=reward+gamma*value;edges.append(value)
edges.reverse();direct=r[0]+gamma*r[1]+gamma**2*4
assert abs(edges[0]-direct)<1e-12 and abs(direct-7.94)<1e-12
report['reward_indexing']={'leaf_value':4,'child_continuations':[6.6,4],'incoming_edge_returns':edges,'root_expanded_sum':direct}
# The location of a normalization changes the units of the reward/value sum.
normalize=lambda v:(v-0)/10
reward,continuation=2.,4.
a=normalize(reward+.9*continuation);b=reward+.9*normalize(continuation)
assert abs(a-.56)<1e-12 and abs(b-2.36)<1e-12
report['normalization_convention']={'normalize_whole_return':a,'reward_plus_normalized_continuation':b,'scope':'Distinct arithmetic conventions; not a reproduced benchmark or an upstream bug claim.'}
# Compression can omit irrelevant detail, but not distinctions needed by targets.
def merged_mse(pred):return ((pred-1)**2+(pred+1)**2)/2
assert merged_mse(0)==1 and merged_mse(-.2)>1 and merged_mse(.2)>1
report['latent_aliasing']={'two_reward_targets':[1,-1],'best_single_prediction':0,'irreducible_mse':1,'scope':'Equal weighting, same action, identical latent representation forced for two different reward targets.'}
print(json.dumps(report,indent=2))
