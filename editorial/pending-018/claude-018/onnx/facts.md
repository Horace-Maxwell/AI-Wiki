# onnx — fact sheet (batch 018)

## Scope

**This article answers:** what ONNX (Open Neural Network Exchange) is: a portable, serialized format for a model's computation graph, with standard data types and built-in operators; the structure of a model (ModelProto: ir_version, opset_import, graph), a graph (topologically sorted nodes, initializers, typed inputs/outputs, single static assignment), a node (op_type, domain, named inputs/outputs, attributes); inputs versus attributes; static shapes with dimension variables (dim_param) for dynamic sizes; the three version numbers (IR version, operator set version, model version) and how an operator is identified by (domain, op_type, since_version); breaking changes force a new opset (Softmax-11 vs Softmax-13 as worked case); exporting from PyTorch (tracing/scripting exporter vs TorchDynamo exporter, dynamic_axes/dynamic_shapes, unsupported operators); runtimes using ONNX Runtime as example (execution providers, graph optimization levels, online/offline optimization); limits: unsupported operators, traced control flow, dynamic shapes, numerical differences between runtimes.

**Neighbouring topics (catalogue IDs):**
- `model-compilation` (published): graph capture, IRs, lowering, kernel generation. Link it.
- `computational-graphs`, `operator-fusion`, `model-serving`, `tensors`, `quantization` (published, linkable).
- `edge-ai`, `mobile-inference`, `browser-inference`, `ml-containers` (later in 018): inline code only.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `onnx-ir-spec-v1190-scoped-018` | onnx/onnx docs/IR.md at tag v1.19.0 (commit 57b9c6a, committed 2025-08-26), raw Markdown. Read: Purpose, Components, Runtime Agnostic, ONNX Versioning, Extensible computation graph model, Models table, Model Semantics, Optional Metadata, Operator Set Identifiers, Operator Sets, Operators, Functions, Graphs, Names Within a Graph, Nodes (incl. input/output values, attributes, variadic, optional, external data), Standard data types, Tensor definition, element types, I/O types, Static tensor shapes, Attribute types, Other metadata, Training related information, Other specification documents. Not read: the Multi-Device Configuration section (IR ≥ 11). Also read docs/Overview.md at the same tag. |
| `onnx-versioning-v1190-scoped-018` | onnx/onnx docs/Versioning.md at tag v1.19.0, read in full (principles, SemVer, IR versioning, operator versioning, operator sets with example, model versioning, Released Versions table). |
| `onnx-operators-v1190-scoped-018` | onnx/onnx docs/Operators.md at tag v1.19.0: the ai.onnx index table header and rows for Add, Gemm, MatMul, Relu, Softmax, Gelu; the full operator sections for Gemm, Gelu, Softmax (v13) and Relu; plus the Softmax-11 entry of docs/Changelog.md at the same tag. Nothing else of these very long generated files. |
| `pytorch-onnx-export-docs-28-scoped-018` | PyTorch 2.8 documentation pages docs.pytorch.org/docs/2.8/onnx.html (overview), onnx_torchscript.html (sections from "Example: AlexNet" through "Adding support for operators / ONNX exporter internals", i.e. tracing vs scripting, pitfalls, limitations, differences in operator implementations, unsupported indexing) and onnx_dynamo.html (overview, dependencies, simple example, comparison with TorchScript exporter, when conversion fails, metadata, and the torch.onnx.export parameter list down to dynamic_shapes). Not read: symbolic-function details, custom operator sections, FAQ, the rest of the API reference. |
| `onnxruntime-graph-opt-docs-2026-scoped-018` | ONNX Runtime docs page "Graph optimizations" as archived by the Wayback Machine on 2026-07-27 (snapshot 20260727064231), read in full. Plus the "Execution Providers" overview page archived 2026-07-12 (snapshot 20260712155740), read in full. The ONNX Runtime GitHub repository could not be reached on 2026-12-04 (404), so no tagged ONNX Runtime release was read; the docs snapshot is dated, not versioned. |

## Key claims

1. ONNX's overview: frameworks compute over dataflow graphs, each with its own proprietary graph representation; ONNX provides a common IR so developers can move models between frameworks and hardware vendors can optimize for one format. [overview]
2. ONNX consists of (1) an extensible computation graph model, (2) standard data types, (3) built-in operators; (1)+(2) form the IR specification. [IR Components]
3. Up to IR version 6 ONNX addressed only inference; from IR version 7 it also supports training models. [IR Components]
4. ONNX does not prescribe how a runtime works: an implementation may interpret the model, generate code from it, implement it in hardware, or combine these. [IR Runtime Agnostic]
5. ONNX specifies a portable serialized format; it need not be the form a framework uses internally. [IR Extensible computation graph model]
6. A model (ModelProto) holds ir_version, opset_import, producer name/version, domain, model_version, doc_string, graph, metadata and optional training info and functions. opset_import lists the operator sets; an implementation must support all operators in the set or reject the model. [IR Models table]
7. An inference model's semantics is a stateless function: same input, same output (except random-number operators). [IR Model Semantics]
8. An operator set is identified by (domain, version); its version increases monotonically; the default ONNX operator set is imported implicitly, and every operator in a graph must be declared by an imported operator set. [IR Operator Set Identifiers, Operator Sets, Operators]
9. An operator's since_version equals the opset version where it was first published; once STABLE, its syntax and semantics must not change in later opsets. [IR Operators]
10. Information reaches operators either as inputs (values computed at run time) or attributes (constants fixed when the graph is built, e.g. trained coefficients). [IR Operators; Attributes]
11. A function is an operator defined by expansion into a subgraph of other operators; a runtime without a dedicated kernel may inline the body. [IR Components, Functions]
12. A graph is a topologically sorted, acyclic list of nodes plus initializers (named constant tensors) and typed inputs/outputs; node outputs must have unique names (single static assignment); edges are formed by matching names. [IR Graphs, Nodes]
13. Main-graph inputs and outputs must declare a shape with known rank; each dimension may be a number, a dimension variable (dim_param string) or unknown; a dimension variable has the same value across the whole graph. [IR Graphs; Static tensor shapes]
14. Large tensors may be stored as external data in a separate file referenced by relative path. [IR External Tensor Data]
15. Element types include float16/32/64, bfloat16, several float8 formats, float4e2m1, int4–int64, uint4–uint64, complex, string, bool. [IR Tensor Element Types]
16. Three independent versions: IR version, operator (opset) version, model version; only IR and operator versioning are mandated policies. [Versioning principles]
17. An operator is identified as (domain, op_type, since_version). Breaking changes include adding/removing/renaming attributes (even optional with a default), changing inputs/outputs, changing supported types, or new behaviour with the same signature (example: implicit broadcasting in Mean). Semantic changes require a new operator version in a new operator set. [Versioning, Operator versioning]
18. The empty domain "" denotes the standard ONNX operators; other domains are vendor extensions. [Versioning, Operator sets]
19. Released versions: ONNX 1.0 had IR 3, opset 1; ONNX 1.16.0 IR 10, opset 21; 1.17.0 IR 10, opset 22; 1.18.0 IR 11, opset 23; 1.19.0 IR 12, opset 24. [Versioning Released Versions table]
20. Gemm computes Y = alpha·A′·B′ + beta·C with optional transposes; current version since opset 13 (earlier 1, 6, 7, 9, 11). [Operators Gemm]
21. Gelu was added in opset 20 (exact erf form, or tanh approximation via attribute). [Operators Gelu]
22. Softmax-11 coerces the input to 2-D at `axis` (default 1) and normalizes over the flattened trailing block; Softmax-13 normalizes along one axis, default −1. [Changelog Softmax-11; Operators Softmax]
23. PyTorch's torch.onnx converts a torch.nn.Module's computation graph to an ONNX graph; two exporters exist, selected by `dynamo=True/False`. [pytorch onnx.html]
24. The TorchScript-based exporter traces the model by running it once: control flow is not recorded (loops and ifs are unrolled to the traced path), and inputs are fixed unless declared dynamic; scripting preserves control flow but supports only a Python subset. [pytorch onnx.html; onnx_torchscript Tracing vs Scripting]
25. During tracing, NumPy/Python values become constants; dict outputs are flattened and string outputs silently removed. [onnx_torchscript Avoiding pitfalls, Limitations]
26. Unsupported operators cause "Couldn't export operator" errors; options: avoid the operator, register a custom symbolic function, or contribute one. [onnx_torchscript Adding support for operators]
27. By default the exported model's shapes match the example inputs exactly; dynamic_axes (TorchScript exporter) or dynamic_shapes (dynamo exporter) mark axes as dynamic; opset_version selects the target default opset (must be ≥ 7). [onnx_dynamo export API]
28. The dynamo exporter captures an FX graph via TorchDynamo bytecode analysis and is described as the recommended export path in 2.8. [onnx_dynamo overview; export API]
29. PyTorch docs: due to different operator implementations, an exported model may give results on different runtimes that differ from each other or from PyTorch, normally numerically small. [onnx_torchscript Differences in Operator Implementations]
30. ONNX Runtime executes ONNX models through execution providers (CPU, CUDA, TensorRT, OpenVINO, DirectML, CoreML, NNAPI, QNN, XNNPACK and others); GetCapability assigns nodes or subgraphs to an EP; the provider list is a priority order with CPU as fallback. [ORT EP page]
31. ORT graph optimizations come in levels: basic (semantics-preserving rewrites: constant folding, redundant node elimination, Conv+Add/Mul/BatchNorm fusions; applied before partitioning, so for all EPs), extended (complex fusions such as GELU, LayerNorm, attention; after partitioning, CPU/CUDA/ROCm nodes only) and layout (NCHWc on CPU). All are enabled by default. [ORT graph optimizations]
32. Optimizations run online at session creation or offline, saving the optimized model; offline models must be used with the same options and compatible hardware (e.g. AVX2 layout). [ORT graph optimizations]
33. Some CUDA/ROCm fusions use approximations (GELU approximation is off by default); ORT reports a BERT SQuAD F1 of 87.05 vs 87.03. [ORT graph optimizations]

## Equations

$$Y=\alpha\,A'B'+\beta\,C$$
A′, B′ optionally transposed inputs. Gemm (Operators.md).

$$\operatorname{Softmax}_{13}(x)_i=\frac{\exp(x_i)}{\sum_{j\in\text{axis}}\exp(x_j)}$$
Normalization along the single chosen axis (default last). Softmax-11 instead normalizes over all elements from `axis` onward after flattening.

$$\text{since}(op,\,v)=\max\left\{\,s\in S_{op} : s\le v\,\right\}$$
Our notation: for imported opset v, the operator version used is the largest since_version ≤ v (consistent with the Versioning example table); if the set is empty the operator is unavailable.

## Worked example (example.py, numpy + json only, under 0.1 s)

A toy JSON exchange format modeled on (not equal to) ONNX. Prints:
- Exported model: 3489 bytes of JSON, 4 nodes, 131 weights, opset 13.
- Framework vs interpreter in float64: bitwise equal True, max diff 0.0e+00.
- Dimension variable N: batch 1 and 7 run, outputs (1, 3) and (7, 3); a model exported with fixed batch 5 rejects a 3-row input.
- Gelu with opset 17 rejected (needs opset ≥ 20); Gelu with opset 20 accepted; FancyAct rejected as unknown.
- Softmax on a 2×3×4 tensor: opset-11 semantics give last-axis sums [0.276, 0.274, 0.45] for the first item; opset 13 gives [1.0, 1.0, 1.0]; max diff 0.465.
- Gemm+Relu fusion: 3 nodes instead of 4, bitwise equal output (fused op declared in a private domain toy.fused).
- float32 runtime vs float64: max diff 1.0e-07, same argmax.
- float32 sum of 100000 numbers: sequential −87.368652, numpy pairwise −87.368736, float64 −87.368747.

## Exercises (with answers)

1. Understanding: what is the difference between an input and an attribute? — Inputs are values known at run time (graph inputs, initializers, node outputs); attributes are constants fixed in the graph (IR Operators/Attributes).
2. Hand calculation/evidence: operator X has since_versions 1, 6, 13. Which one applies at opset 11? at 13? at 5? — 6; 13; 1. At opset 5, version 1 (6 > 5).
3. Hand calculation: Softmax-11 with axis=1 on a tensor of shape (2, 3, 4): how many numbers in each normalized group, how many groups? Softmax-13 default? — Softmax-11 flattens to (2, 12): 2 groups of 12. Softmax-13 axis −1: 6 groups of 4.
4. Boundary: a traced model has `if x.sum() > 0: ... else: ...`. Export with an input where sum > 0, then run on an input where sum < 0. What happens? — The ONNX graph contains only the traced branch, so it silently computes the wrong branch; use scripting or the dynamo exporter, or rewrite with tensor ops (PyTorch docs).
5. Transfer: you must deploy to a runtime that only supports opset 17, and your model uses Gelu. Options? — Re-export targeting opset 17, where the exporter must decompose Gelu into older ops (Erf, Mul, Add…); or replace Gelu; or use a newer runtime. A loader that only knows opset 17 must reject a node needing opset 20.

## Chinese terminology

| English | 中文 |
|---|---|
| Open Neural Network Exchange | 开放神经网络交换（ONNX） |
| intermediate representation (IR) | 中间表示（IR） |
| computation graph | 计算图 |
| operator | 算子 |
| operator set (opset) | 算子集（opset） |
| node | 节点 |
| initializer | 初始化器 |
| attribute | 属性 |
| domain | 域 |
| single static assignment | 静态单赋值 |
| topological order | 拓扑顺序 |
| dimension variable | 维度变量 |
| dynamic shape | 动态形状 |
| export / exporter | 导出 / 导出器 |
| tracing / scripting | 追踪 / 脚本化 |
| runtime | 运行时 |
| execution provider | 执行提供者 |
| graph optimization | 图优化 |
| constant folding | 常量折叠 |
| operator fusion | 算子融合 |
| breaking change | 破坏性变更 |

## Pitfalls for the writer

- Our JSON format is a toy; ONNX uses Protocol Buffers (IR.md says .proto files are the normative syntax).
- Do not claim ONNX's founding date or founders: not in the sources read.
- ORT docs are a dated archive snapshot, not a release; say "the documentation (archived July 2026)".
- The 87.05 vs 87.03 F1 is ORT's own evaluation of approximations, one model.
- "Recommended" dynamo exporter is PyTorch 2.8 doc wording; do not generalize to later versions.
- Bitwise equality in our example holds because both sides call the same numpy matmul in float64; across real runtimes expect small differences.
- The fused GemmRelu is our toy; ORT's internal fused ops are not described in the pages read.
