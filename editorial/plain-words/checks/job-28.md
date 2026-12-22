- ucb: English called the totals 1.36 and 0.87 the bonus → says they are totals after adding the bonus
- thompson-sampling: "button 1 win 1/3 of the time" meant picked, not won → button 1 still gets picked 1 time in 3
- contextual-bandits: 85% needs both settings equally common, unstated → stated
- dqn: "shared knobs" unexplained → adjustable numbers shared by all rooms/screens
- prioritized-replay: "restores the fair average of 1" meant nothing → each memory counts as much as with an even pick
- policy-gradients: "pays 1 on move 1" unclear → the right second choice pays 1; left path is the best left path
- actor-critic: "positive surprise" without the current guess → start scored 0, surprise 0.8

Checked 20 topics, changed 7. AI check, not a human review.

## Second read

- multi-armed-bandits: "6 scores, not all 18 scores" read twice → you never see the other 2 buttons
- ucb: "arm", "UCB1" in the example → choices and bonus
- thompson-sampling: "range of plausible win rates", "drawing plausible rates" → believable rates, random draw
- dqn: "delayed target scores", "knobs that all rooms share" → older copy; four rooms and one reward
- experience-replay: "3 slots, overwrites" and "duplicate" compressed → records pushed out, repeats
- target-networks: "live number", "blending in" → slow copy moves a quarter of the way
- double-dqn: "live network", "delayed target network" → learning network and older copy
- dueling-dqn: "two branches", "combines them cleanly" → two numbers added
- prioritized-replay: 7/3, 7/6, 7/12 too hard → third drawn 4 times as often, counts 4 times less
- distributional-rl: "score buckets" and "shift them back" → chance of each score; risk hidden by the average
- policy-gradients: "baselines", "all 4 paths" jargon → one route against the other
- reinforce: "bounce 9 times more wildly", "0 bounce" → steady against jumpy; "log-probability" meaning
- actor-critic: "surprise is 0.8" unexplained → 0.8 better than expected
- advantage-estimation: six decimals in one example → surprises 1, 2, 3 with halving
- trpo: "weight 0.001", "shift score 1.61" → one situation in 1000
- ppo: "ratio ceiling 1.2", "advantage 1", "flattens the score" → chance 0.5 overshoots; builds no wall
- ddpg: "position x", "critic’s slope" → a shown number; as the critic advises
- td3: "target critics", "capped wiggle" → two score judges, blur the next move

Checked 20 topics, changed 18. AI check, not a human review.

## Last pass

- td3: the second case of the twin-critic guesses was garbled -> says the lower guess, 0.7, is too low

Read 20 topics, corrected 1. AI check, not a human review.
