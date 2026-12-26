/**
 * These examples use a desktop runtime. The check compares these IDs with
 * all Python fences, so a new browser incompatibility must be investigated.
 */
export const desktopExamples = {
  'git-reproducibility': {
    en: 'This example runs Git commands in a temporary repository. Install Git first and make sure git --version works in a terminal.',
    zh: '这个例子会在临时仓库中执行 Git 命令。请先安装 Git，在终端运行 git --version 确认能找到它。',
    packages: '',
  },
  'parallel-computing': {
    en: 'This program starts two Python processes. Save the script as a file so both workers can import it.',
    zh: '这个例子会启动两个 Python 进程。把脚本保存为文件，工作进程才能重新导入它。',
    packages: '',
  },
  sentencepiece: {
    en: 'Training a tokenizer uses native threads. Run this file on your computer to see how the three models split the same text.',
    zh: '训练分词器需要系统线程。在电脑上运行脚本，比较三种模型如何切分同一段文字。',
    packages: 'sentencepiece==0.2.1',
  },
  environments: {
    en: 'The script creates a temporary Python environment and compares it with the interpreter you used to start it. It needs the venv module.',
    zh: '脚本会创建一个临时 Python 环境，再和启动它的解释器做比较。需要 venv 模块。',
    packages:
      'numpy==1.26.4 pandas==2.2.3 python-dateutil==2.9.0.post0 pytz==2026.2 tzdata==2024.1 six==1.16.0',
  },
  'ai-risk-management': {
    en: 'The browser version of NumPy rejects an integer conversion in this simulation. Use the 64-bit Python setup below.',
    zh: '浏览器里的 NumPy 无法完成模拟中的整数类型转换。请用下面列出的 64 位 Python 环境复算。',
    packages: 'numpy==1.26.4',
  },
  'secure-aggregation': {
    en: 'Use the desktop NumPy build below. The browser build reports an error during the counting step.',
    zh: '浏览器里的 NumPy 在计数步骤会报错。请使用下面指定的桌面版本。',
    packages: 'numpy==1.26.4',
  },
} as const;
export type DesktopTopic = keyof typeof desktopExamples;
export function desktopExample(id: string) {
  return Object.hasOwn(desktopExamples, id) ? desktopExamples[id as DesktopTopic] : null;
}
