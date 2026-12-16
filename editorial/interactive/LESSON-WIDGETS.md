# Widgets for lessons 11–33

Import each from `'../../../components/lesson/<Name>'` (default export), always with `client:load locale="zh"` or `"en"`. The widget goes near the top, right after the daily-life opening, with one sentence that says what to do and what to look for. Describe only what is listed here. Refer to buttons by their exact text.

| Widget | Props | What the reader sees and does |
| --- | --- | --- |
| FunctionPlot | `show={['triple','line','square']}` (default) or `show={['exp','log']}` | Buttons choose the machine: `3x`, `2x + 1`, `x²` / `exp(x)`, `log(x)`. Slider 放进去的数 x / "Number in, x". Shows 放进去 1 → 3x → 出来 3 and the same pair as a black dot on the blue graph. Starts at 1. |
| SlopePlot | `mode="line"` | A line through 0. Slider 把线变陡或变平 / "Make the line steeper or flatter", −3 to 3. Green = across 1, orange = height change, and "Slope = 3 ÷ 1 = 3" below. |
| SlopePlot | `mode="curve"` | The curve x². Slider 站在 x = / "Stand at x =" (starts at 3). Buttons 横走 1, 0.5, 0.1, 0.01 / "Across 1" …. Shows height change and slope: 7, 6.5, 6.1, 6.01. Dashed line = the straight line with that slope. |
| ChainMachine | | Three boxes: degrees warmer 1 → ×3 → extra cups 3 → ×6 → extra money 18. Three sliders change the degrees, cups per degree, and money per cup. |
| TwoKnobMap | | Map of height = a² + b², darker is higher, black ball starts at a 2, b 1 (height 5). Orange arrow = gradient (4, 2). Sliders a, b. Button 反着箭头走一步 / "Step against the arrow" moves 0.1 × gradient the other way: a 1.6, b 0.8, height 3.2. 重新开始 / "Start over". |
| VectorPlane | `mode="add"` | Two arrows, blue a [2, 3] and orange b [4, 1]; drag a tip or use sliders. Black line = the sum [6, 4], dashed lines show one arrow moved to the end of the other. Shows both lengths (3.61, 4.12). |
| VectorPlane | `mode="dot"`, `names={['柠檬水','顾客']}` | Arrows [2, 3] and [5, 1]. Shows "Score = 2 × 5 + 3 × 1 = 13" and a sentence saying above 0 / exactly 0 / below 0. Arrows go from −5 to 5. |
| MatrixGrid | | Tables 口味偏好 / "What they like" (Customer A 5, 1; B 1, 4) and 饮料的味道 / "How drinks taste" (sweet 2, 4; sour 3, 1), all editable, and Scores 13, 21 / 14, 8. Press a score to light up its row and column and see the sum. |
| DrawBag | | Ten balls (5 red, 3 blue, 2 green). Buttons 摸 1 次 / 摸 10 次 / 摸 1000 次 / 清空, "Draw once" / "Draw 10 times" / "Draw 1000 times" / "Clear". Each ball goes back before the next draw. Table: expected, drawn, actual share; the black mark on each bar is the expected share. |
| LineFit | (none) or `squares` | The five days and a line. Sliders w (starts 2) and b (starts 10). Average miss 10.4 at the start. Button 看看最好的位置 / "Show the best setting" sets w 2.98, b 0.8. With `squares`, every miss is a square and the number is the average square (loss). |
| DescentPlot | | Bowl-shaped loss over knob w (0 cups at 0°, so cups = w × temperature), ball starts at w = 0. Buttons 学习率 0.0002, 0.001, 0.003 / "Learning rate …"; 走一步 / "Take a step". The next step is written out as a calculation. 0.001 reaches the bottom near 3.0156 in a few steps, 0.0002 creeps, 0.003 jumps further each time and leaves the chart. |
| SigmoidPlot | | S-curve from score −6…6 to chance 0…1. Slider 得分 / "Score". Buttons 后来：来了 / 后来：没来, "They came back" / "They did not". Shows the chance given to what happened and the loss −log(…). |
| SoftmaxBars | (none), `names={[…3]}`, `temperature` | Three options with scores 2, 1, 0, a column exp(score) and the share (0.665, 0.245, 0.09). A slider per score, −3…5. With `temperature`, one more slider 0.2–3. |
| BendyFit | | Seven known days and a line. Slider 允许线弯几次 / "How much the line may bend" 1–6. Button 用新日子检验 / "Test it on new days" shows six new days in orange. Average miss on known days: 4.33, 4.08, 4.08, 3.03, 3.03, 0; on new days: 2.51, 2.51, 2.56, 2.61, 2.85, 9.13. |
| NeuronPlay | | Temperature 28 × 3 + weekend 1 × 10 + bias 1 = 95 cups. Sliders for temperature, both weights and bias; buttons 平日 / 周末, "Weekday" / "Weekend". |
| BendBuilder | | Adds three pieces: height × ReLU(x − start). Starts as 1 × ReLU(x − 1) − 2 × ReLU(x − 3): a tent with its top, 2, at x = 3. Third piece is 0 until changed. Buttons 用 ReLU / 不用 ReLU, "With ReLU" / "Without ReLU": without it the sum is always one straight line. |
| XorNet | | Four buttons for the two switches. Two inputs, two hidden neurons, one output, every number shown: h1 = ReLU(a + b), h2 = ReLU(a + b − 1), out = h1 − 2 × h2. |
| BackpropGraph | | x 2, w1 3, w2 4, target 20: h 6, out 24, loss 16. Button 往回退一格 / "Go back one link" reveals orange slopes one at a time: out 8, w2 48, h 32, w1 64, each with its calculation. Sliders w1, w2. |
| NetTrainer | | 120 dots in two colours. Buttons for the pattern (两半, 对角, 圆圈 / Two halves, Opposite corners, Circle) and 1, 2, 4 or 8 neurons. 开始训练 / "Start training", 只走一步 / "One step". Shows epoch, loss, number correct. Opposite corners: 8 neurons get 120 of 120 after 3,000 epochs; 1 neuron gets 71. |
| ConvPaint | | Paint a 6 × 6 picture (0 dark, 1 bright; right half bright at the start). Window 3 × 3: 找竖边 / 找横边 / 数亮格, "Find upright edges" / "Find flat edges" / "Count bright squares". Result 4 × 4: 0 3 3 0 in every row. Press a result to see its sum. Last grid keeps the largest of each 2 × 2 block. |
| MemoryFade | | Eight steps; press an input to switch it between 0 and 1. new memory = keep × old + input: 1, 0.5, 0.25, 0.125 …. Slider for how much to keep. |


# Widgets for lessons 34–45

| Widget | Props | What the reader sees and does |
| --- | --- | --- |
| NextWordCount | | Editable text "the cat sat on the mat the cat ran". Table of what follows the current word, with count and share: after "the": cat 2 ÷ 3 = 0.667, mat 1 ÷ 3 = 0.333. Button 抽下一个词 / "Draw the next word" adds one word at random by share; 重写一句 / "Start a new sentence". After "ran" it stops, because it has seen nothing after it. |
| MiniNext | (none) or `controls` | The site's own small model (English only, 1 MB download). Three openings as buttons. Top 5 next pieces with chances. 抽下一块 / "Draw the next piece". Its sentences are only half sensible; say so. With `controls`: sliders 温度 / "Temperature" 0.2–2 and 只从前几名里抽（top-k） / "Draw only from the top (top-k)" 1–50, starting at 5. |
| TokenCutter | | Words low, lower, lowest cut into letters. 合并这一对 / "Merge this pair" merges the most common neighbours: l + o (3), lo + w (3), low + e (2), then no pair appears twice and it stops: low / lowe r / lowe s t. Below, the reader's own English text is cut by the small model; the starting text gives 12 tokens, and strawberry becomes ␣st ra w b err y. |
| EmbeddingMap | | cat [4, 1], dog [4, 2], car [1, 5] on a plane, movable with buttons and two sliders. Dot products: cat·dog 18, cat·car 9, dog·car 14. Below, real neighbours from the small model: two → three 0.89, four 0.8, five 0.75; can → may 0.85, must 0.78; before → after 0.71; smaller → larger 0.8 (used in the same places, opposite meaning). |
| AttentionMix | | "it" looks back at cat, sat, because with scores 2, 1, 0: weights 0.665, 0.245, 0.09, line thickness = weight. Values [1, 0], [0, 1], [1, 1] mix to 0.755 and 0.335. A slider per score. The scores are made up for the lesson. |
| QkvSteps | | Tokens the [1, 0] and cat [1, 1]. Buttons choose who asks; 下一步 / "Next step" reveals K, V, Q · K, ÷ √2, softmax. When cat asks: Q [1, 2], K [1, 1] and [1, 2], V [2, 0] and [1, 3], scores 3 and 5, then 2.121 and 3.536, weights 0.196 and 0.804, result [1.196, 2.413]. The three matrices: Wq [[1, 0], [0, 2]], Wk [[1, 1], [0, 1]], Wv [[2, 0], [-1, 3]]. |
| MaskGrid | | the cat sat down. Buttons 不遮 / 遮住后面的词, "No mask" / "Hide later words", and a button per word. Score table and weight table. With the mask, later scores are −∞ and their weights 0; cat's row: scores 2, 1 → weights 0.73, 0.27. |
| BlockTour | | A 3 × 4 table (the, cat, sat) followed through five numbered steps: coming in, change from attention, add it back, change from the small network, add it back again. Always 3 × 4. |
| SoftmaxBars | `temperature` | As in lesson 25 plus a 温度 / "Temperature" slider. Shares for scores 2, 1, 0: at 0.5: 0.867, 0.117, 0.016; at 1: 0.665, 0.245, 0.09; at 2: 0.506, 0.307, 0.186. |
| LossCurve | | The real training record of the site's small model: loss on text it has not seen, 7.622 at step 0, 4.392 at 1,000, 4.008 at 5,000, 3.841 at 14,000. Slider for the step; shows exp(−loss): 0.00049 (1 in 2,043) at the start, 0.02147 (1 in 47) at the end. The model has 2,048 tokens and 536,928 parameters and read 2,185,828 tokens of training text. |
| RoleTranscript | | Buttons 你看到的聊天 / 模型读到的文字, "The chat you see" / "The text the model reads", and three training stages: 只会接着写, 学过回答的例子, 又学过人的偏好 / "Only continues text", "Learned from example answers", "Then learned what people prefer". Replies are written for the lesson, not produced by a model. |
| RagSteps | | Three questions, three pages with 3 numbers each. Buttons in order: 1. 给每页打分 / "1. Score each page", 2. 贴进最像的一页 / "2. Paste in the best page", 3. 回答 / "3. Answer". First question [3, 0, 0]: scores 15, 0, 0. Second [0, 3, 1]: 0, 16, 8. Third [0, 0, 3]: 0, 3, 15. |
| TruthGame | | Five confident sentences; the reader chooses 对 / 错 / 光看这句判断不了, "True" / "False" / "Cannot tell from this", and sees how to check each. |


# Widgets for the code lessons and the last lessons

Every `PythonCell` also has 逐行看 / "Watch line by line": one step per line run, the line with its values filled in, the boxes (changed ones yellow, list places just read outlined blue), a separate green area inside a function, and the screen. `steps` on a cell opens it straight away. Recorded by `public/py-steps.py`; the first version of each cell is recorded during the build by `scripts/lesson-steps.mjs`, and changed code is recorded by Python in the page. At most 300 steps.

| Widget | Lesson | What the reader sees and does |
| --- | --- | --- |
| PrintMachine | first-code | Code → what the computer does → screen, with and without quotation marks. |
| ListShelf | lists | Press a position, also the missing one after the end; append; len, sum and average follow. |
| BranchTrack | decisions | Temperature against a dividing line and the path that runs; `mode="miss"` shows a miss as a distance. |
| TotalStack | loops | Running total, with `total = 0` above or inside the loop. |
| KnobSearch | functions | `average_miss` called for knobs 1–5 and the record kept so far. |
| WordTally | counting-words | Fill a dictionary one word at a time from any text. |
| ErrorReader | errors | Last line, line number, boxes, then choose a repair. |
| ArrayRows | numpy | Five places computed at once; or a plain list repeated. |
| PromptGrow | chat-assistant, using-llms (`limit`) | The whole chat is sent again each time; a small window cuts off the start. |
| ToolLoop | using-llms | Question, request, result and answer in one growing prompt. |
| SureTone | limits | Any number sounds equally sure; adding up settles it. |
