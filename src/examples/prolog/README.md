# Prolog article companion / Prolog 正文配套示例

From the repository root / 在仓库根目录运行：

```sh
npm run setup:prolog
npm run demo:prolog
npm run test:prolog
```

The first command installs the separate, locked `swipl-wasm@8.0.7` package with lifecycle scripts disabled. It needs npm registry access once; the demonstration and eight test cases then run locally. Use Node 26.7.0 and Python 3.12 (the CI versions). The package wraps the actual compiled SWI-Prolog engine `swi(10,1,13,[])`, architecture `wasm-emscripten`. Package and engine version numbers differ.

第一条命令按锁文件安装独立的 `swipl-wasm@8.0.7`，禁用安装脚本；首次安装需要访问 npm。之后示例与八项测试在本地运行。CI 使用 Node 26.7.0、Python 3.12。执行的是编译后的真实 SWI-Prolog 引擎，其版本号与 npm 包版本号不同。

`routes.pl` and `runtime/run.mjs` match the complete Prolog and JavaScript fences in both published articles. Tests extract the formal English program, compare both locales and standalone files, then run actual engine queries. The route oracle independently enumerates vertex sequences and orders their clause proofs; it is not a simulated Prolog interpreter. Output has one runtime-version JSON line followed by eleven demonstration lines.

测试直接读取正式正文，核对中英代码、独立程序与驱动一致，再调用真实引擎。路线参照独立枚举顶点序列并排序子句证明，不模拟 Prolog。主程序输出一行运行版本 JSON 和十一行演示结果。

This teaching program covers finite DAG routes, answer order, variable freshness, cut, finite-failure negation, and an inference-budget stop. It is not a shortest-route solver. A budget stop is `unknown`; the bounded collector discards partial answers. `query.mjs` accepts trusted local test programs and queries only. Neither the runtime nor its dependencies are needed to build or read the static website; CI checks it in a separate job. No native `swipl` run is claimed.

本例涵盖有限无环图路线、答案顺序、变量新鲜化、剪切、失败即否定与推理预算。预算耗尽返回 `unknown`，有界收集器丢弃部分答案。测试适配器只接收可信本地测试输入。静态网站的阅读与构建不依赖此运行包；CI 单独验证它。没有声称运行过原生 `swipl`。

All companion code is original project code. The dependency comes from the [official SWI-Prolog npm project](https://github.com/SWI-Prolog/npm-swipl-wasm); its BSD-2-Clause package license and bundled-component notices apply to the installed dependency. No engine binary or dependency source is checked into this repository. Read the installed package's `LICENSE.txt` before redistributing those components.

配套代码为本项目原创。依赖包及其捆绑组件遵循各自许可；本仓库只提交锁文件，不提交引擎二进制或第三方源码。
