"""Two original finite probes for DPG objective and critic-gradient caveats."""
from fractions import Fraction as F
import json,math


def central(fun,point,j,h=1e-6):
    plus,minus=list(point),list(point)
    plus[j]+=h;minus[j]-=h
    return (fun(plus)-fun(minus))/(2*h)


def main():
    # s0 goes to s1 with probability action; otherwise it terminates with0.
    # At s1, reward=action and the episode terminates. Policy actions=(x,y).
    gamma,x,y,b=F(9,10),F(2,5),F(7,10),F(1,5)
    start=lambda z:float(gamma)*z[0]*z[1]
    behavior_value=lambda z:float(gamma)*(z[0]+float(b))*z[1]
    start_gradient=[gamma*y,gamma*x]
    behavior_objective_gradient=[gamma*y,gamma*(x+b)]
    replay_actor_direction=[gamma*y,gamma*b]
    assert start_gradient==[F(63,100),F(9,25)]
    assert behavior_objective_gradient==[F(63,100),F(27,50)]
    assert replay_actor_direction==[F(63,100),F(9,50)]
    for fun,want in [(start,start_gradient),(behavior_value,behavior_objective_gradient)]:
        for j,number in enumerate(want):assert math.isclose(central(fun,[float(x),float(y)],j),float(number),abs_tol=1e-9)
    # Tiny value error does not control its derivative without regularity bounds.
    epsilon,frequency=.01,1000.
    critic=lambda a:epsilon*math.sin(frequency*a)
    h=1e-7;derivative=(critic(h)-critic(-h))/(2*h)
    assert abs(derivative-10)<2e-8
    assert all(abs(critic(i/1000))<=epsilon for i in range(-1000,1001))
    print(json.dumps(dict(status='passed',scope='Two independent teaching counterexamples, not DDPG training or benchmark replication.',
      objective=dict(gamma=str(gamma),policy=list(map(str,[x,y])),behavior_first_action=str(b),start_return=str(gamma*x*y),behavior_weighted_value=str(gamma*(x+b)*y),
          exact_start_gradient=list(map(str,start_gradient)),exact_behavior_objective_gradient=list(map(str,behavior_objective_gradient)),replay_actor_direction=list(map(str,replay_actor_direction))),
      critic_gradient=dict(value_error_bound=epsilon,analytic_derivative_at_zero=epsilon*frequency,finite_difference=derivative)),indent=2))


if __name__=='__main__':main()
