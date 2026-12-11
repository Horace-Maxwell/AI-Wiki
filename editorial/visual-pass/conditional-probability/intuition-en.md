<h2 id="intuition">After an alarm, which group should you count?</h2>

Suppose we have an invented table of 100 machines: 18 are faulty and trigger an alarm, 2 are faulty without alarming, 8 are healthy yet trigger an alarm, and 72 are healthy and stay quiet. Imagine picking one machine uniformly at random from these 100. We analyze only the model defined by this table.

| Machine condition | Alarm | No alarm | Total |
|---|---:|---:|---:|
| Faulty | 18 | 2 | 20 |
| Healthy | 8 | 72 | 80 |
| Total | 26 | 74 | 100 |

Once you know the machine alarmed, you count inside the 26 alarming machines: $18/26 = 9/13$ are faulty. If instead you know the machine is faulty, you count inside the 20 faulty machines: $18/20 = 0.9$ alarm. Both ratios share the same numerator, 18, but they shrink to different denominators and answer different questions.
