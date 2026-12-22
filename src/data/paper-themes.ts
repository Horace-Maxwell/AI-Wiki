import type { Bilingual } from '../lib/types';

/** The shelves of the paper guides, in reading order. */
export const paperThemes: { id: string; title: Bilingual; about: Bilingual }[] = [
  {
    id: 'beginnings',
    title: { en: 'How it began', zh: '一切的开始' },
    about: {
      en: 'What a computer can do, whether it can think, and the first programs that tried.',
      zh: '计算机能做什么，它会不会思考，以及最早去试的那些程序。',
    },
  },
  {
    id: 'learning',
    title: { en: 'Learning from examples', zh: '从例子中学习' },
    about: {
      en: 'Methods that find a rule in data, many of them still in daily use.',
      zh: '从数据里找出规律的方法，其中很多今天每天都在用。',
    },
  },
  {
    id: 'networks',
    title: { en: 'Neural networks', zh: '神经网络' },
    about: {
      en: 'How networks learn, and the fixes that let them grow deep.',
      zh: '神经网络怎样学习，以及让它能变深的那些改进。',
    },
  },
  {
    id: 'vision',
    title: { en: 'Seeing', zh: '看懂图像' },
    about: {
      en: 'Telling what is in a picture, where it is, and what the scene looks like from elsewhere.',
      zh: '认出图里有什么、在哪里，以及换个位置看会是什么样。',
    },
  },
  {
    id: 'language',
    title: { en: 'Words and sentences', zh: '词与句子' },
    about: {
      en: 'From counting words to the design behind today’s chatbots.',
      zh: '从数单词，到今天聊天机器人背后的设计。',
    },
  },
  {
    id: 'llm',
    title: { en: 'Large language models', zh: '大语言模型' },
    about: {
      en: 'Making them bigger, cheaper, more useful and more honest, and testing the claims.',
      zh: '让它们更大、更省、更有用、更诚实，也检验这些说法。',
    },
  },
  {
    id: 'generative',
    title: { en: 'Making new pictures', zh: '生成新图像' },
    about: {
      en: 'Programs that draw what no camera ever saw.',
      zh: '画出从没被拍到过的画面。',
    },
  },
  {
    id: 'rl',
    title: { en: 'Learning by trying', zh: '边试边学' },
    about: {
      en: 'Games, rewards, and learning which choice pays off later.',
      zh: '游戏、奖励，以及学会哪种选择以后才见效。',
    },
  },
  {
    id: 'speech',
    title: { en: 'Speech and sound', zh: '语音与声音' },
    about: {
      en: 'Writing down what was said, and making a voice.',
      zh: '把说的话写下来，也造出声音。',
    },
  },
  {
    id: 'graphs',
    title: { en: 'Connections, search and recommendations', zh: '关系、搜索与推荐' },
    about: {
      en: 'Finding the right item among millions, and learning from who is linked to whom.',
      zh: '从几百万件东西里找到对的那件，从“谁和谁相连”中学习。',
    },
  },
  {
    id: 'science',
    title: { en: 'Robots and science', zh: '机器人与科学' },
    about: {
      en: 'Arms that grasp, cars that steer, proteins that fold, weather that changes.',
      zh: '会抓东西的手臂、会转弯的车、折叠的蛋白质、多变的天气。',
    },
  },
  {
    id: 'trust',
    title: { en: 'Fair, private and safe', zh: '公平、隐私与安全' },
    about: {
      en: 'What goes wrong when these programs meet people, and how to notice.',
      zh: '这些程序遇上真实的人时会出什么错，怎样发现。',
    },
  },
];
