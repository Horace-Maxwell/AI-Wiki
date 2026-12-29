import type { EvidenceCheck } from './types';
export default {
  alvinn: {
    claim: {
      en: 'A steering output can show competing peaks near a fork.',
      zh: '在岔路附近，转向输出可能出现相互竞争的峰。',
    },
    overreach: {
      en: 'The strongest steering peak identifies the driver’s intended destination.',
      zh: '转向输出中最强的峰能确定驾驶者想去的目的地。',
    },
    why: {
      en: 'A local image may support either road. Choosing one steering angle supplies no evidence about the route a person intended. The limited trial also leaves other road conditions untested.',
      zh: '局部画面可能同时支持两条路。选出一个转向角并没有给出乘车人想走哪条路线的证据。有限试验也没有覆盖其他道路条件。',
    },
  },
  'flocks-herds-schools': {
    claim: {
      en: 'Local steering rules can produce plausible collective motion in a simulation.',
      zh: '局部转向规则能在模拟中产生可信的群体运动。',
    },
    overreach: {
      en: 'A realistic-looking flock identifies the exact rules animals follow.',
      zh: '模拟的群体看起来逼真，就确定了动物实际遵循的精确规则。',
    },
    why: {
      en: 'Different local interactions can produce similar group shapes. To distinguish them, compare predicted individual responses to observed trajectories under changing conditions.',
      zh: '不同的局部互动可以产生相似的群体形状。要分辨这些机制，可以在变化条件下用个体的实测轨迹检查预测反应。',
    },
  },
  'rapidly-exploring-random-trees': {
    claim: {
      en: 'A larger Voronoi cell attracts more extension attempts under uniform sampling.',
      zh: '均匀采样时，较大的沃罗诺伊区域会吸引更多扩展尝试。',
    },
    overreach: {
      en: 'The vertex chosen most often also produces the most successful extensions.',
      zh: '被选中次数最多的顶点也会产生最多成功扩展。',
    },
    why: {
      en: 'Put a wall close to that vertex. It can keep winning nearby samples while proposed paths run into the wall. Count attempts and accepted extensions separately.',
      zh: '在这个顶点旁放一堵墙。它仍可能频频赢得附近样本，延伸路径却被墙挡住。尝试次数和获准扩展次数要分开数。',
    },
  },
  'highly-accurate-protein-structure-prediction': {
    claim: {
      en: 'A low aggregate structural error can coexist with a poorly predicted region.',
      zh: '总体结构误差低，局部仍可能预测得很差。',
    },
    overreach: {
      en: 'The median domain error gives an accuracy guarantee for each location.',
      zh: '结构域误差的中位数给出了每个位置的精度保证。',
    },
    why: {
      en: 'A median summarizes a collection of domains, and a domain score already aggregates positions. Two levels of summarization can hide where the largest discrepancies lie.',
      zh: '中位数汇总多个结构域，每个结构域的分数又已经汇总许多位置。两次汇总都可能掩盖最大偏差在哪里。',
    },
  },
  graphcast: {
    claim: {
      en: 'The fraction of forecast targets won depends on which targets are counted.',
      zh: '预报指标的胜出比例取决于统计了哪些目标。',
    },
    overreach: {
      en: 'Every target in the win count represents an independent forecast experiment.',
      zh: '胜负统计中的每个目标都代表一次独立预报实验。',
    },
    why: {
      en: 'Neighboring times, regions and pressure levels can share the same forecast error. A single weather system can affect several scores together. Account for that dependence when judging uncertainty.',
      zh: '相邻时刻、区域和气压层可能共享同一预报误差。一个天气系统可以同时影响多项得分。判断不确定性时要考虑这种相关性。',
    },
  },
  'physics-informed-deep-learning-part': {
    claim: {
      en: 'A field can satisfy the differential equation and still violate the initial data.',
      zh: '一个场能满足微分方程，却违反给定的初始数据。',
    },
    overreach: {
      en: 'A small equation residual at the sampled points identifies the unique intended solution.',
      zh: '采样点处的方程残差很小，就确定了唯一想要的解。',
    },
    why: {
      en: 'Try the zero field in this example. It satisfies the equation and the two side boundaries. Now test it at the initial time. The discrepancy appears immediately.',
      zh: '把零场代进这个例子。它满足方程和两侧边界。再到初始时刻检查，差异立刻出现。',
    },
  },
  'rt-2-vision-language-action': {
    claim: {
      en: 'A robot can reuse a practiced motion when it recognizes a new verbal description.',
      zh: '机器人认出新的文字描述后，可以复用练过的动作。',
    },
    overreach: {
      en: 'Correctly identifying the object demonstrates a new motor skill learned from text alone.',
      zh: '正确辨认物体，证明机器人只靠文字学会了一项新运动技能。',
    },
    why: {
      en: 'Separate choosing a familiar action for a new referent from acquiring a new way to move. The first can improve while the robot’s action repertoire stays fixed.',
      zh: '把为新指代物选择熟悉的动作，和学会一种新动作分开。前者可能进步，机器人会做的动作种类却没变。',
    },
  },
  'domain-randomization-transferring-deep-neural': {
    claim: {
      en: 'Randomizing simulated appearance can help localization on the real images tested.',
      zh: '随机改变模拟外观可能改善在所测真实图像上的定位。',
    },
    overreach: {
      en: 'Varying texture also validates transfer to any unseen geometry or camera setup.',
      zh: '改变纹理还验证了向任意新几何形状或相机设置的迁移。',
    },
    why: {
      en: 'List the dimensions that varied in training and the conditions in the real test. A new shape can change the silhouette in ways no texture variation produced.',
      zh: '列出训练时变化的维度和实测时的条件。新形状会改变轮廓，这种变化可能从未通过纹理随机化出现过。',
    },
  },
  'diffusion-policy': {
    claim: {
      en: 'Executing a longer action prefix can reduce how often the policy must replan.',
      zh: '执行较长的动作前缀可以降低策略重新规划的频率。',
    },
    overreach: {
      en: 'Fewer planning calls guarantee a quicker response to an unexpected change.',
      zh: '规划调用更少，保证对意外变化的反应更快。',
    },
    why: {
      en: 'Introduce a disturbance just after the first action. A long committed prefix delays the next observation that can change the plan. Total compute and reaction delay can move in opposite directions.',
      zh: '在第一个动作刚结束时加入扰动。若已经决定连续执行较长的前缀，下一次能改变计划的观测就得等更久。总计算量与反应时延可以朝相反方向变化。',
    },
  },
} satisfies Record<string, EvidenceCheck>;
