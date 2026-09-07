<h2 id="intuition">Who should predict the bicycle?</h2>

Imagine a street image containing a bicycle and a pedestrian. A detector must name them and draw their boxes. The [R-CNN family](/en/wiki/rcnn/) makes candidate regions explicit. Original YOLO instead turns the whole image into one fixed collection of box and class outputs. The name expands to *You Only Look Once*: the detector predicts from an image-wide network pass. It does not mean there is no training, feature extraction or post-processing.

Divide the image into an S×S grid. The cell containing an object's center is responsible for that object. A large bicycle may cross many cells; its center still chooses the training cell. Each cell predicts B boxes but only one shared vector of K class values. Each box has four geometric outputs and one confidence output. Thus the total number of scalar outputs is

$$N=S^2(5B+K).$$

The CVPR2016 paper uses S=7, B=2 and K=20: 1,470 scalar outputs describing 98 candidate boxes. These are not 98 independently classified regions. The two boxes in a cell share its class values. This distinction explains both the compact representation and its difficulty with crowded cells. [YOLOv1 §2][v1]

The family name now covers several research and software branches. Their numbers are not a single team's uninterrupted release sequence. Start with the original mechanism, then ask what later systems changed: the output representation, features, target assignment, training loss or inference procedure.

<h2 id="theory">From a grid to boxes and training signals</h2>

### Decode the original representation

Use zero-based row r and column c. The original x/y outputs are offsets within a cell; width and height are relative to the image. For the implementation below, store signed root-size outputs s_w and s_h. The decoded normalized center and size are

$$x_g=\frac{c+x}{S},\quad y_g=\frac{r+y}{S},\quad w=s_w^2,\quad h=s_h^2.$$

The corners are center minus/plus half the size. Multiply horizontal coordinates by image width and vertical coordinates by image height when pixel coordinates are needed. The final layer is linear in the original paper; this is not a sigmoid-based guarantee that all offsets or scores lie between zero and one. The root-output convention follows the fixed Darknet `sqrt=1` implementation. [Original architecture and training][v1], [fixed training and decoder][darknet]

Call box confidence a and a cell's class value p_k. The intended confidence represents object presence times localization quality, while p_k represents a class conditional on an object. Class-specific detection scores multiply them:

$$z_{jk}=a_jp_k.$$

For a cell with class values [0.8,0.2] and box confidences [0.7,0.2], the score rows are [0.56,0.14] and [0.16,0.04]. The relative class preference is shared. This rank-one score structure cannot independently represent “the first box is a bicycle, the second is a pedestrian” in that cell. Raw linear outputs need not be calibrated probabilities. [YOLOv1 §2][v1]

### Decide responsibility before taking a gradient

For each target, compare the B decoded boxes in its center cell with the target box. The paper assigns responsibility to the predictor with the highest current intersection over union (IoU). The fixed Darknet implementation falls back to center/size distance when every IoU is zero. Our teaching implementation chooses the first predictor on an exact tie and rejects two targets in one cell rather than silently discarding one. [Responsibility and loss][v1], [implementation][darknet]

Let R contain responsible cell–predictor pairs and O contain occupied cells. Let u collect the four raw geometric outputs, u* the encoded target, q the responsible box's current IoU, and y the cell's one-hot class target. With assignment and q held fixed for this update, our explicit squared-error objective is

$$\begin{aligned}
L_{\mathrm{coord}}&=5\sum_{(i,j)\in R}\|u_{ij}-u_i^*\|_2^2,\\
L_{\mathrm{obj}}&=\sum_{(i,j)\in R}(a_{ij}-q_{ij})^2,\\
L_{\mathrm{noobj}}&=\tfrac12\sum_{(i,j)\notin R}a_{ij}^2,\\
L_{\mathrm{class}}&=\sum_{i\in O}\|p_i-y_i\|_2^2,\\
L&=L_{\mathrm{coord}}+L_{\mathrm{obj}}+L_{\mathrm{noobj}}+L_{\mathrm{class}}.
\end{aligned}$$

The encoded target is [cell x offset, cell y offset, positive square root of width, positive square root of height]. A nonresponsible box in an occupied cell still receives the no-object confidence penalty. Background cells receive confidence supervision but no box-coordinate or class target. This mask follows the fixed implementation; “no object” must not be misread as “only cells with no object.” [Paper equation 3][v1], [confidence initialization and responsible replacement][darknet]

For a responsible box, the derivatives of this explicit objective are

$$\nabla_uL=10(u-u^*),\qquad \frac{\partial L}{\partial a}=2(a-q).$$

These are true derivatives with respect to the displayed output slots. They do not differentiate through discrete assignment or through q. Recomputing IoU while perturbing coordinates checks a different function. The original manual Darknet update uses scaled target-minus-output values, with a different sign/factor convention; its final `cost` is overwritten by the squared norm of those updates. Do not compare that diagnostic number directly with the objective above. [Fixed implementation][darknet]

The square-root representation also has a subtle consequence. Raw roots +0.5 and −0.5 both decode to width 0.25. Against target root +0.5, however, their coordinate errors differ. Equal decoded boxes do not imply equal training loss. This follows from the chosen parameterization, not from a difference in IoU.

### What v2 and v3 changed

YOLOv2 removes the fully connected detection layers and predicts relative to anchor shapes. It clusters training-box dimensions using 1−IoU as the distance and predicts classes for each anchor instead of sharing a class vector across a cell. It also adds batch normalization, brings finer-resolution features into the detection map, and varies input resolution during training. YOLO9000 is the related joint detection/classification training system; it is not simply another spelling of every YOLOv2 model. [YOLO9000 v1, §2 and introduction][v2]

With feature-grid offsets c,r, raw outputs t and anchor sizes p_w,p_h, the v2/v3 decoding rule uses sigmoid centers and exponential relative sizes. In the following form the grid is H×W and anchor sizes are already normalized by image size:

$$\begin{aligned}
x_g&=\frac{c+\sigma(t_x)}{W},&y_g&=\frac{r+\sigma(t_y)}{H},\\
w&=p_w e^{t_w},&h&=p_h e^{t_h}.
\end{aligned}$$

A zero size logit preserves its anchor dimension; a logit of ln 2 doubles it. A zero center logit puts the center halfway across the cell. Unlike the original linear center outputs, sigmoid centers stay within their predicting cell for finite mathematical logits. Floating-point saturation can reach an endpoint. [YOLOv2 direct location prediction][v2], [YOLOv3 §2.1][v3]

YOLOv3 uses independent sigmoid class predictions with binary cross-entropy, allowing overlapping labels instead of requiring one softmax choice. Its objectness target convention also differs from the original IoU-rescored confidence. The paper describes three detection scales, with upsampling and concatenation to combine coarser semantic features with finer spatial features; the Darknet-53 feature extractor uses residual connections. “Anchor-free” is therefore not a property of every YOLO. [YOLOv3 §§2.1–2.4][v3]

Each v3 scale has H×W×A×(5+K) outputs, where A is the number of anchors per cell. With three anchors, 80 classes and hypothetical 13×13, 26×26 and 52×52 maps, there are 10,647 boxes and 904,995 scalar outputs. Those are counts derived from these supplied shapes, not measured accuracy or backbone cost.

### A family map, not a leaderboard

The following entries identify major branches within this edition. Original papers support the stated research directions; overview-only readings do not establish every internal detail or reproduce their reported gains.

| Branch and period | What to investigate | Evidence |
|---|---|---|
| YOLOv4, 2020; Bochkovskiy, Wang and Liao | Combinations of architecture, augmentation and training choices, including Mosaic and self-adversarial training; improvements need not come from one new layer | [Original abstract][v4] |
| YOLOv5, 2020 onward; Ultralytics | The original v1.0 configuration has three anchor groups and multi-scale outputs. The later YOLOv5u documentation describes an anchor-free, objectness-free split head; do not interchange their model formats | [Original configuration][v5cfg], [v5u documentation][v5doc] |
| YOLOX, 2021; Ge and colleagues | An anchor-free design, separate prediction branches and SimOTA target assignment; output geometry and the choice of positive training candidates are separate decisions | [Original abstract][x] |
| YOLOv6, 2022; Li and colleagues | Industrial deployment, training choices and quantization; the deployment representation and runtime matter alongside the network | [Original abstract][v6] |
| YOLOv7, 2022; Wang, Bochkovskiy and Liao | Training techniques intended to improve a real-time detector; examine which changes affect training and which affect inference | [Original abstract and title][v7] |
| YOLOv8, 2023; Ultralytics | An anchor-free split prediction head; the documentation dates release to 10 January 2023 | [Fixed official overview][v8doc] |
| YOLOv9, 2024; Wang, Yeh and Liao | Programmable Gradient Information (PGI) and GELAN: training-gradient paths and network aggregation are explicit design targets | [Original abstract][v9] |
| YOLOv10, 2024; Wang and colleagues | Consistent dual assignments intended to support inference without a separate NMS step; this is a specific training/inference design | [Original abstract][v10] |
| YOLO11, 2024; Ultralytics | Continued feature and training changes; the fixed configuration retains P3/P4/P5 outputs and identifies C3k2 and C2PSA modules | [Official overview][v11doc], [configuration][v11cfg] |
| YOLOv12, 2025; Tian, Ye and Doermann | Attention as a central detector design choice, under real-time computation constraints | [Original abstract][v12] |
| YOLOv13, 2025; Lei and colleagues | HyperACE and FullPAD: high-order feature relationships and cross-network information distribution, as proposed by the authors | [Original abstract][v13] |
| YOLO26, 2026; Ultralytics | The cutoff documentation describes a default one-to-one, NMS-free path, removal of Distribution Focal Loss, and the MuSGD/Progressive Loss/STAL training recipe | [Fixed official documentation][v26doc] |

This map is not an exhaustive inventory of every fork using the name. Nor is “higher number” evidence of later publication or better performance: the first v7 report is dated July 2022, while the cited v6 report is dated September 2022. A comparison must name the repository, version, model size, task, data and inference configuration. Names alone do not supply those conditions.

<h2 id="implementation">A small head whose numbers can be checked</h2>

The original NumPy program below runs a full linear output head from a supplied feature vector, assigns targets, computes all four loss terms and their output gradients, takes one weight update, and decodes boxes and class scores. A second decoder demonstrates the v3 anchor and independent-class representation. It does not include a CNN backbone, image-recognition training, v3 training or NMS. Follow the existing [NMS chapter](/en/wiki/nonmaximum-suppression/) after scoring candidates.

The hand-picked initialization makes the first responsible box exact. Its confidence is 0.7 instead of target IoU 1, giving 0.09. The other confidence contributes 0.5×0.2²=0.02. Class values [0.8,0.2] against [1,0] contribute 0.08. Total loss is 0.19. Unit-norm features make a weight step of 0.1 produce a simple output-space step; the fixed-target loss becomes 0.125.

@@PROGRAM@@

Actual output in the recorded Python 3.12 / NumPy 1.26.4 environment:

@@OUTPUT@@

For F supplied features and N output slots, the dense head costs O(FN) time and stores FN weights. Original-style decode costs O(S²BK); matching M targets then costs O(MB). The `assign` function first decodes the grid, so its full cost includes both terms. Loss/gradient computation costs O(S²(B+K)). These costs exclude the feature extractor. V3 decoding is linear in its supplied box–class outputs; increasing grid resolution increases that work even if the Python function is unchanged.

There are deliberate boundaries. The packed per-cell arrays are not Darknet's flat memory layout. The code uses B=2 from the paper; the pinned `yolov1.cfg` uses B=3 and 1,715 outputs. The distance fallback always chooses a nearest box, without reproducing the original code's initial distance bound of 20 or its optional forced/random branches. Image-normalized target centers may be inside the image while parts of a box lie outside it; this example does not clip boxes. [Fixed configuration][v1cfg], [implementation][darknet]

The accompanying checks compare all output derivatives against finite differences across multiple cells and array layouts, verify the head's weight gradient, and test background, ties, zero-area predictions, target collisions, negative roots and v3 decoding. These checks establish the small program's behavior; they do not establish detection accuracy on photographs.

<h2 id="limitations">The output design is only part of a detector</h2>

The original shared class vector limits crowded-cell representation, and a coarse grid can make nearby small objects difficult to distinguish. Later per-anchor or anchor-free outputs change the bottleneck; they do not make small-object data, target assignment or feature resolution irrelevant. “Anchor-free” means no predefined anchor shapes in that design, not “no spatial coordinates” or “no positive-target assignment.”

One network pass can still produce duplicate boxes. Original YOLO discusses NMS; claims of NMS-free inference belong to particular later designs and configurations. In this edition, YOLO26 claims are tied to the official repository at the 4 September 2026 cutoff. Live documentation read afterward uses different wording for the default and optional paths, so it is not silently substituted for the fixed version. [Original inference][v1], [cutoff documentation][v26doc]

For an application, first define which misses and false alarms matter. Evaluate the same dataset split, label policy and IoU metric; keep input size, model size, hardware, precision, batch size and preprocessing/post-processing scope explicit. Include latency distributions and memory on the actual deployment path. A published FPS number under another setup cannot decide your deployment. See [object-detection evaluation](/en/wiki/object-detection/).

<h2 id="exercises">Four ways to check the mechanism</h2>

### 1. Count what is really independent

An original-style detector has S=7, B=2 and K=20. How many boxes and scalar outputs does it produce? Can its two boxes in one cell choose independent class preferences?

<strong>Answer:</strong> There are 49×2=98 boxes and 49×(10+20)=1,470 scalar outputs. The class vector is shared by the cell; multiplying it by two confidences changes scale, not the relative preference between classes.

### 2. Change an unresponsible confidence

Keep the example's responsible box and all class values fixed. Increase the other box's confidence from 0.2 to 0.4. What happens to total loss?

<strong>Answer:</strong> Its contribution rises from 0.5×0.2²=0.02 to 0.5×0.4²=0.08. Total loss rises from 0.19 to 0.25. The box is in an occupied cell but still has a no-object confidence target because it is not responsible.

### 3. Equal boxes, unequal gradients

Two outputs use width roots +0.5 and −0.5, against target root +0.5. Are their decoded widths and coordinate penalties equal? What is the derivative of the width-root coordinate term for each?

<strong>Answer:</strong> Both widths are 0.25. Their weighted penalties are 0 and 5×(−1)²=5. Derivatives are 0 and −10. Squaring in the decoder does not make the training objective indifferent to root sign.

### 4. Transfer the calculation to an anchor head

An H=2, W=3 grid predicts a box from row 1, column 2. Center logits are zero. The normalized anchor size is [0.1,0.3] and size logits are [ln 2,ln 0.5]. What box center and size result? Does knowing the model is “YOLO” tell you whether inference needs NMS?

<strong>Answer:</strong> The center is [2.5/3,1.5/2]=[5/6,0.75]; the size is [0.2,0.15]. The family name does not determine the post-processing path. Check the exact version and inference configuration; a decoder alone does not remove duplicates.

<h2 id="research">Read an architecture through its contracts</h2>

For each paper or repository, write down five contracts: what each output means, how a target selects positive outputs, which loss reaches each output, how raw outputs become boxes and scores, and what inference does with duplicates. This makes comparisons more informative than a list of module names.

Start with the original representation and loss, then read v2's anchor parameterization and v3's per-box class/scales sections. Use the family map to locate the next research direction. The newer-paper entries are bounded abstract-based introductions; they are not full paper guides, independently verified performance rankings or a claim that every named architecture was implemented here. The code, formulas and exercise answers above describe the narrower computations actually shown.
