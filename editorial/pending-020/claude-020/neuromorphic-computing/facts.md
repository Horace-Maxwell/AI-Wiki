# neuromorphic-computing — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-06. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every fact carries a locator into a source actually fetched and read. Nothing here is dated after 2026-09-04; every chip number is the authors' own, from the dated paper cited, and is not a claim about current products.

## Scope

**This article answers:** what neuromorphic computing is (Mead's 1990 coinage and how the term widened); the design ideas — let device physics compute (analog), co-locate memory and computation, communicate sparse spike events, update only when activity requires it; two landmark digital spiking chips, IBM's TrueNorth (2014) and Intel's Loihi (2018), with their numbers as published; how energy per synaptic event is measured and why comparisons with CPUs, GPUs and supercomputers are setting-specific and partly contested; on-chip learning and the algorithm gap; limits.

**Neighbouring topics (catalogue IDs):**
- Published, link these: `energy-efficiency` (general AI energy; do not repeat), `ai-hardware-history` (broader hardware history), `gpu-computing` (the GPU baseline neuromorphic papers argue against), `memory-bandwidth` (the von Neumann bottleneck idea), `parallel-computing`, `edge-ai` (low-power deployment), `predictive-coding` (Mead's adaptive retina passes on only prediction errors — one sentence, optional), `lasso` (Loihi's benchmark problem), `artificial-neuron`.
- Batch-020 sibling, prerequisite, write as inline code only: `spiking-neural-networks` (owns the LIF neuron, coding, STDP and surrogate-gradient training; here recall LIF in one sentence and point there).
- Optional inline code: `reservoir-computing`.

## Kind and level

- kind: `engineering`
- level: `advanced`

## Proposed titles and descriptions

- en title: "Neuromorphic computing: hardware that computes with spikes"
- zh title: "神经形态计算：用脉冲计算的硬件"
- en description: "Where the idea came from (Mead, 1990), how chips such as TrueNorth and Loihi co-locate memory and computation and move only sparse spike events, what their published energy figures do and do not show, and a runnable toy comparing event-driven and clock-driven simulation of the same network."
- zh description: "这一想法的来源（Mead，1990），TrueNorth、Loihi 等芯片如何把存储与计算放在一起、只传递稀疏的脉冲事件，它们公布的能耗数字能说明什么、不能说明什么；附一个可运行的玩具，比较同一网络的事件驱动与时钟驱动模拟。"

## Sources (all fetched and read 2026-12-06)

| ID | What | URL (use for reference links) |
|---|---|---|
| `mead-neuromorphic-electronic-systems-1990-scoped-020` | Carver Mead, "Neuromorphic Electronic Systems", *Proceedings of the IEEE* 78(10):1629–1636, October 1990 (invited paper; received 1 Feb 1990). Scanned publisher PDF from CaltechAUTHORS (record 53090); 8 pages; journal page = PDF page + 1628. Exponents checked on page images where the text layer was garbled. | https://authors.library.caltech.edu/53090/ |
| `merolla-truenorth-2014-scoped-020` | Paul A. Merolla, John V. Arthur, … Dharmendra S. Modha (20 authors, IBM Research and others), "A million spiking-neuron integrated circuit with a scalable communication network and interface", *Science*, 2014. Read the authors' manuscript with supplementary text (40 pages) from the first author's site; published Science layout, volume and page numbers not compared. Locators are manuscript PDF pages and supplement section numbers (S1–S13). | http://paulmerolla.com/merolla_main_som.pdf |
| `davies-loihi-2018-scoped-020` | Mike Davies, Narayan Srinivasa, Tsung-Han Lin, et al. (Intel Labs and others), "Loihi: A Neuromorphic Manycore Processor with On-Chip Learning", *IEEE Micro*, January/February 2018, pp. 82–99. Read the publisher PDF hosted by UC Berkeley's Redwood Center for Theoretical Neuroscience. Locators are journal pages. | https://redwood.berkeley.edu/wp-content/uploads/2021/08/Davies2018.pdf |
| `schuman-neuromorphic-survey-2017-scoped-020` | Catherine D. Schuman, Thomas E. Potok, Robert M. Patton, J. Douglas Birdwell, Mark E. Dean, Garrett S. Rose, James S. Plank, "A Survey of Neuromorphic Computing and Neural Networks in Hardware", arXiv:1705.06963v1 (19 May 2017), 88 pages (most of it references). Locators are arXiv pages and section numbers. | https://arxiv.org/abs/1705.06963 |
| `neftci-surrogate-gradient-2019-scoped-020` | Neftci, Mostafa & Zenke, "Surrogate Gradient Learning in Spiking Neural Networks", arXiv:1901.09948v2 (2019). Shared with `spiking-neural-networks` (same row). Used here only for two hardware-related remarks. | https://arxiv.org/abs/1901.09948 |

**Not read (do not cite as read):** Schuman et al. 2022, "Opportunities for neuromorphic computing algorithms and applications" (Nature Computational Science) — only the abstract page was visible; the article is paywalled, so nothing beyond its existence may be used. Mahowald & Mead's silicon retina papers, Mead's 1989 book, SpiNNaker, BrainScaleS and Neurogrid papers, Loihi 2 or any later chip, and any GPU benchmark of these chips — known only through the read sources. No claims about products after 2018 may be made.

## Key claims

### Origin: Mead 1990
1. Mead's abstract: biological information processing works on different principles from those engineers usually use; for problems with ill-conditioned input where the computation can be specified in relative terms, biological solutions are "many orders of magnitude" more effective than digital ones; he attributes this mainly to using elementary physical phenomena as computational primitives and representing information by relative values of analog signals rather than absolute digital values; this needs adaptation to compensate for component differences, which leads naturally to learning systems. [Mead p. 1629, abstract]
2. Mead's 1990 estimates: a typical microprocessor did about 10 million operations per second at about 1 W — about 10⁻⁷ J per operation on one chip and about 10⁻⁵ J per operation for a whole computer; the ultimate silicon technology he could envision would dissipate on the order of 10⁻⁹ J per operation at chip level. [Mead p. 1629; exponents checked on the page image]
3. Comparing with the brain, Mead states the brain is "a factor of 1 billion" more efficient than then-present digital technology and a factor of 10 million more efficient than the best digital technology he could imagine; a state-of-the-art digital system would still need 10 MW to process information at the rate of one human brain. [Mead pp. 1629–1630] — Mead's back-of-envelope estimates. Do NOT quote his per-operation brain energy or his synapse count: as printed they are internally inconsistent (the page image shows "10⁶ J" for the brain's energy per operation, evidently a dropped minus sign, and "about 10¹⁶ synapses" × "about ten times/s" alongside "10¹⁶ … operations/s").
4. Mead argues the gap is not in the devices: charging a minimum-size transistor gate took about 10⁻¹³ J (about 10⁻¹⁵ J expected in ten years), close to neural efficiency; the loss is in how devices are used — a factor of about 100 because most node capacitance is wire, and about 10,000 transistors switched per digital operation, together about a factor of 1 million. [Mead p. 1630; checked on page image]
5. Mead names two opportunities: making algorithms more local so data need not be shipped around (digital chips built that way had achieved a 10–100× power reduction), and the remaining factor of about 10⁴ from using device physics instead of building operations from AND/OR gates. [Mead p. 1630]
6. Mead's analog primitives: charge conservation and Kirchhoff's current law give addition for free, node capacitance integrates current over time, both nerve membranes and transistors give currents exponential in voltage, and charge on a floating gate can store an analog value long-term. [Mead pp. 1630–1631]
7. Mead calls systems built on the nervous system's organizing principles, starting from device physics as elementary operations, "neuromorphic systems". [Mead p. 1631]
8. Example: the silicon retina reported by Mahowald (as Mead describes it) uses a hexagonal resistive network to compute a spatially weighted average of photoreceptor inputs; the output is the difference between the local receptor and that average (centre–surround), giving automatic gain control and edge enhancement; transistor offsets cause fixed-pattern errors, which an ultraviolet-adapted floating gate corrects. [Mead pp. 1631–1633]
9. Mead frames the adaptive retina as prediction: a level passes upward only the difference between its prediction and the input. [Mead p. 1634] — optional link to `predictive-coding`.
10. Mead's numbers for that retina: about 10⁵ devices, about 10⁸ operations per second, about 10⁻³ W, i.e. about 10⁻¹¹ J per operation versus about 10⁻⁷ J for a digital design in the same technology — by his estimate four orders of magnitude ahead of digital and five behind the brain. [Mead p. 1635; checked on page image]
11. Mead's conclusion "suggests" adaptive analog systems are 100 times more efficient in their use of silicon and use 10,000 times less power than comparable digital systems, and are more robust to component failure; his group had made hundreds of test chips over eight years. [Mead pp. 1634, 1636] — Mead's 1990 suggestion; keep "suggests".

### How the field widened (Schuman et al. 2017)
12. The term was coined by Mead in 1990 for analog VLSI mimicking neural systems; it has come to cover implementations of biologically inspired or artificial neural networks in or using non-von Neumann architectures. [Schuman §I, p. 1]
13. The survey characterises neuromorphic architectures as highly connected and parallel, low-power, and co-locating memory and processing, and says interest grew with the approaching end of Moore's law, the power problems after Dennard scaling, and the von Neumann bottleneck (low CPU–memory bandwidth). [Schuman §I, p. 1]
14. The survey reviewed over 3,000 papers over a 35-year span. [Schuman §I, p. 1]
15. Among motivations, low-power operation was the most popular in the literature by 2017; the authors note the human brain runs on about 20 W. [Schuman §II, pp. 2–3]
16. Hardware is usually divided into digital, analog and mixed analog/digital; analog systems use device physics, digital ones use Boolean gates; digital systems are usually clocked, but in neuromorphic designs even digital systems tend to be event-driven; analog systems tend to be noisier. [Schuman §V-A, p. 12]
17. FPGAs suit speed-ups over software simulation but, the authors say, are probably not the right approach for a small, low-power system; TrueNorth is a full-custom ASIC, partly asynchronous, with the clock setting the basic time step. [Schuman §V-A1, p. 12]
18. Leaky integrate-and-fire is "one of the most popular" neuron models in neuromorphic systems. [Schuman §III-A4, p. 5]
19. STDP was the most commonly used training algorithm proposed for spiking systems, many systems specified no learning rule at all, and Hebbian/STDP methods had not been shown to be widely applicable. [Schuman §IV-C, p. 11]
20. The authors' outlook (2017): the most intriguing open question is which training/learning algorithms suit neuromorphic systems; developers must look beyond back-propagation; neuromorphic hardware "could" do for SNNs what GPUs did for deep learning by speeding up experimentation; supporting software and clear use cases are lacking. [Schuman §VIII, p. 21; §IX p. 22] — expectations, attribute.

### TrueNorth (Merolla et al., Science 2014)
21. TrueNorth: 5.4 billion transistors, 4,096 neurosynaptic cores, one million programmable spiking neurons and 256 million configurable (non-plastic) synapses, 4.3 cm² in Samsung's 28 nm process, about 428 million bits of on-chip memory. [Merolla pp. 2, 5–6]
22. Each core is a 256-axon × 256-neuron crossbar; cores form a 64 × 64 two-dimensional mesh of routers; neuron dynamics are discretised into 1 ms time steps by a global 1 kHz clock, but otherwise cores run in parallel and event-driven; spikes carry a programmable axonal delay of 1–15 time steps; chips can be tiled. [Merolla pp. 3–5]
23. The authors give three efficiency reasons: neurons draw inputs from shared axon pools so memory and computation are co-located; only sparse spike events travel between cores; active power is proportional to firing activity. [Merolla p. 4]
24. They report that a multiplexed digital implementation of spiking neurons was more efficient than previous designs and keeps one-to-one equivalence between software and hardware (the Compass simulator matches the chip spike for spike). [Merolla p. 3; S9 p. 23]
25. Power density 20 mW per cm² versus 50–100 W per cm² for a typical CPU. [Merolla p. 6]
26. Application: multi-object detection and classification on 400 × 240-pixel, 30 frames-per-second video at 63 mW. [Merolla abstract p. 2; p. 6]
27. On random recurrent benchmark networks deliberately designed to push power as high as possible for a given rate and synaptic density, at 20 Hz average firing and 128 active synapses per neuron the total measured power was 72 mW at 0.775 V, i.e. 26 pJ per synaptic event counting total energy. [Merolla p. 7; S7 pp. 21–22]
28. The authors compare: 176,000 times less energy per event than an optimised simulator running the same network on a general-purpose microprocessor, and 769 times less than SpiNNaker (48 chips with 18 microprocessors each) on a similar network; they state that direct comparison with other platforms is not possible because of different network constraints and capabilities. [Merolla p. 7; S12 pp. 26–27] — in the CPU comparison the CPU's baseline power was neglected, which the authors say underestimates the CPU's energy; the simulator ran 100–200× slower than real time. [S12 p. 26]
29. In operations per watt, TrueNorth delivered 46 billion synaptic operations per second (SOPS) per watt for a typical network and 400 billion SOPS/W for high-rate, dense networks; the authors set this beside the then most efficient supercomputer's 4.5 billion FLOPS per watt but call it "not a direct comparison" (a synaptic operation is a conditional addition of a 9-bit integer, not a floating-point operation; HPC figures are whole-system power, theirs chip-only). [Merolla p. 8; S8 p. 22]

### Loihi (Davies et al., IEEE Micro 2018)
30. Loihi: 60 mm² die in Intel's 14 nm FinFET process, 2.07 billion transistors, 33 MB of SRAM, 128 neuromorphic cores plus three embedded x86 cores; functional from 0.50 V to 1.25 V. [Davies p. 82 abstract; p. 95]
31. Each neuromorphic core implements 1,024 spiking units ("compartments") that can be grouped into neurons with dendritic trees; the mesh protocol scales to 4,096 on-chip cores and, hierarchically, to 16,384 chips. [Davies p. 86]
32. Features named by the authors: hierarchical connectivity, dendritic compartments, synaptic delays and, "most importantly", programmable synaptic learning rules; the learning engine supports pairwise STDP, triplet STDP, reinforcement-style rules with synaptic tags, and rules mixing rate and timing traces. [Davies p. 82; pp. 85, 87]
33. Learning rules must be local: a weight can be changed only by its destination neuron using locally available information such as pre- and postsynaptic spike traces. [Davies p. 85]
34. Loihi uses a variant of the current-based (CUBA) LIF neuron in fixed discrete time steps; instead of a global clock, cores advance time steps by barrier synchronisation messages, and the asynchronous design gates activity so a continuously running clock does not waste power on sparse activity. [Davies pp. 83–84, 88, 94]
35. 16 MB of synaptic memory gives, in its densest 1-bit format, 2.1 million unique synaptic variables per mm² — the authors say over three times TrueNorth's — while its maximum neuron density, 2,184 per mm², is "marginally worse" than TrueNorth's. [Davies p. 95]
36. Pre-silicon energy figures at 0.75 V (from SDF and SPICE simulation, stated to be consistent with early post-silicon characterisation): minimum 23.6 pJ per synaptic spike operation; 120 pJ per synaptic update with pairwise STDP; 81 pJ / 52 pJ per active/inactive neuron update; 1.7 pJ within-tile spike energy; 3.0 / 4.0 pJ per east-west / north-south tile hop. [Davies p. 96, Table 2]
37. On an earlier iteration (the Loihi predecessor), a spiking locally competitive algorithm solved LASSO sparse-coding problems and was compared with a 1.67 GHz Atom CPU running LARS or FISTA, both chips in 14 nm, at 0.75 V, with similar active area (5 mm²). Ratios Atom/Loihi for 400 / 1,700 / 32,256 unknowns: energy 2.58× / 8.08× / 48.74×; delay 0.27× / 2.76× / 118.18×; energy-delay product (EDP) 0.7× / 22.33× / 5,760×. [Davies pp. 96–97, Table 3] — so at the smallest size the CPU was better on EDP; the abstract's "over three orders of magnitude" refers to the largest problem.
38. Davies et al. write that ANNs are "reasonably well served" by CPUs and GPUs while SNNs are poorly served by conventional architectures, and acknowledge an "ongoing debate" about the value of spikes, calling the skepticism "well founded". [Davies p. 83] — attribute.
39. Pre-silicon FPGA emulation demonstrated on-chip learning examples, including a single-layer classifier with a supervised STDP variant reaching 96 % on MNIST with ten neurons. [Davies p. 97] — authors' preliminary result.

### Algorithms and hardware (Neftci et al.)
40. Neftci et al. note that neuromorphic hardware may impose locality, memory and communication constraints that make BPTT impractical and call for local learning rules; they present surrogate-gradient methods as one way to learn under such constraints on low-power devices. [Neftci p. 9, p. 15, §VI p. 22]
41. They state that binary-neuron networks and neuromorphic hardware dispense with costly floating-point multiplications. [Neftci p. 2] — no numbers.

## Equations

Display equations (identical in both languages):

$$
\text{synaptic ops}_{\text{clock}} = N \cdot K \cdot T, \qquad \text{synaptic ops}_{\text{event}} = K \sum_{t=1}^{T} s_t
$$
Plain reading: a clock-driven design touches every one of the N·K synapses at every one of T steps; an event-driven design touches only the K outgoing synapses of the s_t neurons that spiked at each step. (Example's own model; N neurons, fan-out K, T steps.)

$$
E_{\text{event}} = e_{\text{ev}} \cdot K \sum_t s_t + e_{\text{n}} N T, \qquad E_{\text{clock}} = e_{\text{d}} \cdot N K T + e_{\text{n}} N T, \qquad p^{*} = \frac{e_{\text{d}}}{e_{\text{ev}}}
$$
Plain reading: with assumed per-operation costs, event-driven processing saves energy only while the average spike probability per neuron per step stays below the cost ratio p*. (Example's own back-of-envelope model, assumed costs in arbitrary units.)

$$
E_{\text{per event}} = \frac{P}{N \cdot r \cdot k}
$$
Plain reading: energy per synaptic event is power divided by the number of synaptic events per second (neurons × rate × active synapses). Use ONLY for the exercise below; Merolla et al. report 26 pJ "considering total energy" from their own section S7 procedure, and the rounded operating point gives a different value (see exercise 3).

## Worked example (example.py → example.stdout.txt)

Synthetic, deterministic (numpy seed 7), numpy only, about 2 s. A network of N = 1,000 discrete-time LIF-like neurons (decay 0.9 per 1 ms step, threshold 1, reset 0), each with K = 100 random targets and weight 0.005; each neuron also receives an external kick of size 1 (enough to fire on its own) with probability p_ext per step. 1,000 steps (1 s). Recurrent input is weak, so the firing rate is set mainly by p_ext.

**Part 1** (p_ext = 0.005): the clock-driven and event-driven simulations produce identical spike trains (True). Total spikes 4,924, mean rate 4.92 Hz; 8 spikes occur on the last step and are never delivered inside the window. Clock-driven: 100,000,000 synaptic operations; event-driven: 491,600 (= 4,916 delivered spikes × 100); both 1,000,000 neuron updates. Event-driven synaptic work is 0.0049 of clock-driven (203.4× fewer).

**Part 2** — assumed costs in arbitrary units, explicitly not measurements: event-driven synaptic op 10, dense clocked synaptic op 1, neuron update 2 in both. Rows (p_ext → rate Hz, event ops, event/dense energy ratio): 0.001 → 0.98 Hz, 97,600, 0.029; 0.005 → 4.92 Hz, 491,600, 0.068; 0.020 → 19.82 Hz, 1,979,900, 0.214; 0.100 → 99.98 Hz, 9,988,100, 0.999; 0.200 → 200.91 Hz, 20,072,100, 1.987. Dense ops always 100,000,000; dense energy always 102,000,000 units.

**Part 3** — synaptic break-even spike probability per step = 1/10 = 0.10 → 100 Hz at 1 ms steps (matches the 0.999 ratio at 99.98 Hz).

**Design change the article must disclose:** in the first version, recurrent weights were 0.02 and the sweep went to p_ext = 0.3; at high drive, recurrent excitation ran away and nearly every neuron fired every step. The author lowered the weight to 0.005 and the top drive to 0.2 so that the sweep shows a controlled range; Part 1's spike count did not change. The writer should say "parameters were adjusted after a first run in which activity ran away"; the runaway numbers are not printed and must not be quoted.

**Interpretation allowed:** event-driven processing saves work in proportion to sparsity; whether it saves energy depends on the per-event versus per-dense-operation cost ratio and on the firing rate, which is why published energy advantages are setting-specific. The costs are invented for illustration; TrueNorth's and Loihi's measured numbers are separate and must not be mixed into the toy.

## Exercises (≥4, with full answers)

1. **Understanding.** Name three design choices that Merolla et al. give for TrueNorth's efficiency and the one physical idea Mead puts at the root of neuromorphic design. *Answer:* co-located memory and computation (neurons share axon pools within a core), only sparse spike events travel between cores, and active power proportional to firing activity (claim 23); Mead: use device physics — Kirchhoff addition, capacitive integration, exponential current–voltage, floating-gate storage — as the elementary operations instead of AND/OR gates (claims 5–7).
2. **Hand calculation (toy).** Verify Part 2's ratio at p_ext = 0.005. *Answer:* event energy = 10 × 491,600 + 2 × 1,000,000 = 4,916,000 + 2,000,000 = 6,916,000; dense = 1 × 100,000,000 + 2,000,000 = 102,000,000; ratio = 0.0678 → 0.068 (printed). Break-even: 10·p·N·K·T = 1·N·K·T → p = 0.1 spikes per neuron per step = 100 Hz at 1 ms (Part 3).
3. **Evidence judgment (TrueNorth units).** Merolla et al. report 72 mW at 20 Hz and 128 active synapses per neuron for one million neurons, 26 pJ per synaptic event, and 46 billion SOPS per watt. Convert the last figure to energy per operation and compare. *Answer:* 1/(46 × 10⁹) J = 21.7 pJ per synaptic operation. A naive check from the rounded operating point gives 0.072 W / (10⁶ × 20 × 128 s⁻¹) = 0.072 / 2.56 × 10⁹ ≈ 28 pJ. The three numbers differ because they are computed under different definitions and procedures (total energy per event in S7 vs SOPS per watt for a "typical network" in S8, rounded inputs); an article must quote each as reported, with its definition, and not derive one from another.
4. **Boundary/counterexample.** Davies et al. headline "over three orders of magnitude" better EDP than a CPU. Does Loihi's predecessor always win? *Answer:* No. In Table 3 the EDP ratio Atom/Loihi is 0.7× at 400 unknowns (the CPU is better), 22.33× at 1,700 and 5,760× at 32,256 (claim 37). The headline applies to the largest problem. The toy shows the same pattern for another reason: above 100 Hz the event-driven design loses (ratio 1.987 at 200.91 Hz).
5. **Transfer/method choice.** A team wants to run a standard dense convolutional network as fast as possible for a cloud service, and another wants an always-on keyword detector on a battery-powered sensor with sparse input. Which is the more natural fit for a spiking neuromorphic chip, per the read sources? *Answer:* Davies et al. say ANNs are "reasonably well served" by CPUs/GPUs (claim 38) and the toy shows dense activity erases event-driven savings; Schuman et al. list smart sensors and low-power controllers among proposed use cases (claim 20) and low power is the field's main motivation (claim 15). The sparse, always-on sensor is the more natural candidate — but whether it actually saves energy must be measured on that workload, since all published advantages are setting-specific (claims 27–29, 37).

## Chinese terminology

| English | 中文 |
|---|---|
| neuromorphic computing / engineering | 神经形态计算 / 神经形态工程 |
| neuromorphic system / chip | 神经形态系统 / 神经形态芯片 |
| spiking neural network (SNN) | 脉冲神经网络（SNN） |
| leaky integrate-and-fire (LIF) | 泄漏积分发放（LIF） |
| von Neumann architecture / bottleneck | 冯·诺依曼架构 / 冯·诺依曼瓶颈 |
| co-located memory and computation | 存储与计算同处一地（存算一体） |
| event-driven / clock-driven | 事件驱动 / 时钟驱动 |
| asynchronous circuit | 异步电路 |
| barrier synchronisation | 屏障同步 |
| neurosynaptic core | 神经突触核心 |
| crossbar | 交叉开关阵列 |
| axon / dendrite / compartment | 轴突 / 树突 / 隔室 |
| synaptic event / synaptic operation (SOP) | 突触事件 / 突触操作（SOP） |
| SOPS per watt | 每瓦每秒突触操作数 |
| network-on-chip (NoC), mesh, router | 片上网络（NoC）、网格、路由器 |
| power density | 功率密度 |
| energy-delay product (EDP) | 能量—延迟积（EDP） |
| analog VLSI | 模拟超大规模集成电路（模拟 VLSI） |
| floating gate | 浮栅 |
| silicon retina | 硅视网膜 |
| ASIC / FPGA | 专用集成电路（ASIC）/ 现场可编程门阵列（FPGA） |
| on-chip learning | 片上学习 |
| STDP | 脉冲时序依赖可塑性（STDP） |
| locally competitive algorithm (LCA) | 局部竞争算法（LCA） |
| pre-silicon simulation | 流片前仿真 |

## Outline of the six sections

1. **intuition** — Plain summary: ordinary computers keep memory and arithmetic apart and step every part on a clock; neuromorphic chips keep each neuron's weights next to it and do work only when a spike arrives. Mead's 1990 coinage and his argument that efficiency is lost in how devices are used (claims 1, 4, 7). Name `spiking-neural-networks` inline for the neuron model.
2. **theory** — Mead's analog primitives and two opportunities (5, 6, 10, 11); how the term widened and the design themes (12, 13, 16, 17); event-driven vs clock-driven cost model (equations 1–2); energy-per-event metric (27, 29; equation 3 only as defined).
3. **implementation** — TrueNorth (21–26) and Loihi (30–36) as two worked designs, with all numbers attributed and dated; then the toy (Parts 1–3) with the disclosed parameter change.
4. **limitations** — comparisons are setting-specific and authors' own (28, 29, 37, 38); benchmark networks chosen by the authors (27); pre-silicon vs measured (36); algorithm gap and STDP's limited applicability (19, 20, 40); FPGA vs ASIC trade-off (17); Mead's estimates are 1990 back-of-envelope figures (2–3, 10–11); nothing here describes chips after 2018.
5. **exercises** — the five above.
6. **research** — on-chip learning rules (32, 33, 39, 40); training algorithms for SNNs (20; `spiking-neural-networks`); new devices and materials mentioned by Schuman et al. only at the level of "memristors and other emerging devices are studied" (§V-D p. 16: memristor the most popular new component, also CBRAM, phase-change memory, spin-based and optical components, floating-gate transistors) — attribute; `reservoir-computing` inline optional. No post-2018 chips.

## Pitfalls for the writer

- Every chip number is the authors' own, from the dated paper. Write "Merolla et al. reported (2014) …", "Davies et al. reported (2018) …". Do not call them current.
- Loihi's Table 2 energies are pre-silicon simulation figures (stated consistent with early post-silicon characterisation), not lab measurements. TrueNorth's 26 pJ and 72 mW are measured on the authors' benchmark networks.
- Do not compare TrueNorth's SOPS/W with FLOPS/W as if equivalent; the authors themselves say it is not a direct comparison.
- Do not write "1,000× more efficient than GPUs" or similar: no read source gives a GPU measurement for these chips. The CPU and SpiNNaker comparisons are the only ones made in the read sources.
- The LASSO results were on Loihi's predecessor, not Loihi itself; at 400 unknowns the CPU had better EDP.
- Mead's brain-energy figures as printed contain apparent typos; quote only the "factor of 1 billion" and "10 MW" statements, attributed and dated 1990.
- Loihi's 128 × 1,024 = 131,072 compartments is arithmetic, not a number stated in the paper; it is consistent with 2,184 neurons/mm² × 60 mm² ≈ 131,000. If used, label it as a calculation.
- The toy's energies are invented units; never attach joules to them.
- Schuman et al. 2022 was not read; do not cite it.

## Checker corrections (2026-12-10, independent Claude checker)

- Davies et al. URL: the Redwood Center copy (https://redwood.berkeley.edu/wp-content/uploads/2021/08/Davies2018.pdf) returned HTTP 404 on 2026-12-10. The citation link in data.json and both articles is now the DOI, https://doi.org/10.1109/MM.2018.112130359. The checker re-read the same 18-page publisher PDF from a public copy; every Loihi claim above matched.
- Claim 4: Mead places the expected future figure (about 10⁻¹⁵ J per gate charge, "in ten years") within reach of nervous-system efficiency, not the 1990 figure of about 10⁻¹³ J.
- Claim 11: Mead's word is "suggestion" ("perhaps the most intriguing result of these experiments has been the suggestion that…"), not "suggests"; the article paraphrases without quotation marks.
- Claim 28: Merolla et al. say direct comparison IS possible with the Compass CPU simulator and SpiNNaker, because both support individually programmable neurons and connections; it is other platforms that cannot be compared directly (p. 7).
- Exercise 5: Schuman et al.'s mention of smart sensors as a use case is in §VIII (p. 22: smart sensors or anomaly detectors in Internet-of-Things applications, low-power controllers), not in claim 20 as listed above.
- Neftci et al. (claim 40) is hedged in the source: neuromorphic hardware "may pose certain constraints" that impede BPTT; the article keeps "may".
- Schuman et al. say FPGAs are probably not the right approach for a small low-power system; they do not say that full-custom ASICs are the better choice. The article states only the FPGA judgment and separately that TrueNorth is a full-custom ASIC.
- Example runtime: about 0.4 s with the pinned interpreter on 2026-12-10 (not about 2 s); the article no longer states a runtime. The disclosed design change was confirmed by re-running the first-version parameters (weight 0.02, sweep to 0.3) in the checker's scratch folder: Part 1 still gave 4,924 spikes, and at p_ext 0.1 and above about 993 to 998 Hz (runaway). These runaway numbers are not quoted in the article.
