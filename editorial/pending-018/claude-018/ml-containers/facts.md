# ml-containers — fact sheet (batch 018)

## Scope

**This article answers:** how a model and everything it needs to run (OS libraries, Python packages, code, optionally weights) are packaged as a container image; what an image is under the OCI image specification (manifest, config, ordered filesystem layers, content descriptors and sha256 digests, DiffID and ChainID); how a container differs from a virtual machine (shared host kernel); how layer caching and cache invalidation decide rebuild time and how many bytes move; reproducible environments (pinning packages and base images by digest; builds are not automatically bitwise identical); how GPUs reach a container (NVIDIA Container Toolkit: host driver, runtime hook, NVIDIA_VISIBLE_DEVICES, driver capabilities, CUDA constraints); image size and cold starts; model weights inside versus outside the image; security basics (minimal base image, non-root USER, multi-stage builds) as far as Docker's documentation says.

**Neighbouring topics (catalogue IDs):**
- `model-serving` (published): replicas, autoscaling, cold start in serving. Link.
- `git-reproducibility`, `data-versioning`, `experiment-tracking`, `training-pipelines`, `batch-inference`, `model-registry` (published). Link where relevant; data-versioning already teaches content addressing for data.
- `gpu-memory` (published): link once for GPU memory.
- `reproducibility`, `ml-ci-cd`, `deployment-strategies` (catalogue, not yet written): inline code.
- `onnx` (being checked in batch 018): inline code.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `boettiger-docker-2015-scoped-018` | arXiv:1410.0846 v1 (2 Oct 2014; the arXiv page gives the journal reference ACM SIGOPS Operating Systems Review 49(1), 71–79, 2015; that published version was not read). 9 pp., read in full as pdftotext output: abstract, introduction, four technical challenges, current approaches, DevOps approach, Docker §§1–4, local development, RStudio Server, portable computation and sharing, re-usable modules, versioning, best practices, limitations, conclusions. References not read. |
| `oci-image-spec-v110-scoped-018` | opencontainers/image-spec at tag v1.1.0 (tag object c57b841, 15 Feb 2024), raw Markdown: spec.md (all), manifest.md (all), descriptor.md (all), layer.md (all), config.md (Terminology incl. DiffID, ChainID, ImageID; Properties through config.User…MemorySwap; rootfs; the start of history), image-index.md (opening and the manifests property). Not read: media-types.md, annotations.md, conversion.md, considerations.md, image-layout.md beyond fetching it. |
| `docker-build-docs-e22ec2b-scoped-018` | docker/docs repository at commit e22ec2b (31 Aug 2026), raw Markdown: content/manuals/build/cache/_index.md (all), content/manuals/build/cache/invalidation.md (all), content/manuals/build/building/best-practices.md (sections: multi-stage builds, reusable stages, choose the right base image, rebuild often with --pull/--no-cache, .dockerignore, ephemeral containers, unnecessary packages, decouple applications, sort arguments, leverage build cache, pin base image versions, build and test in CI, FROM, LABEL (start), RUN and apt-get (start), ADD or COPY (start), USER). Not read: CMD, EXPOSE, ENV, ENTRYPOINT, VOLUME, WORKDIR, ONBUILD; multi-stage.md was downloaded but not read. |
| `nvidia-container-toolkit-docs-2026-scoped-018` | docs.nvidia.com container-toolkit "latest" pages as archived by the Wayback Machine (dated snapshots; the install page pins version 1.19.1): Overview (2026-08-02), Architecture Overview (2026-08-01), Installing the NVIDIA Container Toolkit (2026-08-02; prerequisites, apt repository and install, Configuration for Docker, rootless, containerd, CRI-O, Podman), Specialized Configurations with Docker (2026-08-26; GPU enumeration, IMEX channels skimmed, driver capabilities, constraints, Dockerfiles). Read as text extracted from archived HTML. |

## Key claims

1. Boettiger names four technical barriers to reusing research code: "dependency hell", imprecise documentation, code rot (dependencies change and can change results), and barriers to adoption. A cited study found under 50% of software could even be built or installed. [boettiger: Four technical challenges]
2. Two earlier approaches were workflow systems and virtual machines; VM images are criticised as a black box that is hard to inspect, alter or combine. [boettiger: Current approaches]
3. The DevOps idea is to script, not just document, the dependencies from the OS up. [boettiger: DevOps approach]
4. A Docker image is a binary image with software installed, configured and tested; unlike a VM it shares the host's Linux kernel, so it is lighter (hundreds of containers vs a few VMs on a desktop); a container is a running instance of an image. [boettiger: Docker §1]
5. A Dockerfile is a small text script that builds the image, can be version-controlled, documents dependencies down to the OS, and can include tests. But builds are not bitwise identical: later builds install newer package versions unless the package manager is configured otherwise. [boettiger: Docker §2]
6. To guard against code rot, archive a binary copy of the image (a tarball); comparing it with a fresh build of the Dockerfile shows whether rot has changed results. [boettiger: Docker §3; Best practices]
7. FROM builds one image on another; a base can be pinned by version tag or, more precisely, by cryptographic hash. Images are versioned with a git-like hash system, and pulls/pushes send only differences between images. [boettiger: Re-usable modules; Versioning]
8. Limits noted in 2014: Docker relies on the host's Linux kernel (not full virtualisation); on Mac and Windows it runs inside a VM; security issues and image signing were open questions. [boettiger: Limitations]
9. An OCI image consists of a manifest, an optional index, a set of filesystem layers and a configuration. Once built it can be discovered by name, downloaded, verified by hash, trusted through a signature and unpacked into a runtime bundle. [oci spec.md]
10. The manifest's first goal is content-addressable images; it lists a config descriptor and an ordered array of layer descriptors, base layer at index 0; applying the layers in order to an empty directory gives the final filesystem. An image index points to manifests for different platforms. [oci manifest.md; image-index.md]
11. A descriptor holds the media type, the digest and the size in bytes; content from untrusted sources should be verified against the digest, and content of the wrong length should not be trusted. Implementations must support SHA-256 (64 lowercase hex characters). [oci descriptor.md]
12. A layer is a tar archive of a filesystem changeset: additions, modifications and removals; removals are whiteout files named with a .wh. prefix. Layers may be gzip- or zstd-compressed. [oci layer.md]
13. A layer's DiffID is the digest of its uncompressed tar; the ChainID identifies a stack of applied layers by the recursion ChainID(L0) = DiffID(L0), ChainID(L0..Ln) = Digest(ChainID(L0..Ln-1) + " " + DiffID(Ln)), so the same top layer on a different stack gets a different ChainID. Layers should be packed reproducibly to keep DiffIDs stable. [oci config.md]
14. The ImageID is the SHA-256 of the config JSON, which lists each layer's DiffID, so images are content-addressable; changing the config means a new image. Config also carries defaults such as User, Env, Entrypoint, Cmd. [oci config.md]
15. In Docker, each Dockerfile instruction becomes a layer; when a layer changes, it and all later layers are rebuilt, even if they would build nothing different. [docker cache/_index]
16. Cache rules: each instruction is compared with the cached layers; for COPY and ADD a checksum of file metadata (not mtime) decides; for other RUN instructions only the command string is compared, so RUN apt-get update is not re-run just because the remote package lists changed. Order instructions from least to most frequently changed. Changing SOURCE_DATE_EPOCH invalidates the cache from WORKDIR on; a fixed value supports reproducible builds. [docker cache/invalidation]
17. Tags are mutable: a tag such as alpine:3.21 can point to 3.21.1 now and 3.21.4 later. Pinning to a digest guarantees the same image but opts out of automatic security fixes. [docker best-practices: Pin base image versions]
18. Choose a minimal, trusted base image: smaller means faster downloads, a smaller image and fewer vulnerabilities from dependencies. Use separate build and production images; a small image with minimal dependencies lowers the attack surface. Multi-stage builds keep only the files needed to run. [docker best-practices: base image; multi-stage]
19. If a service can run without privileges, switch to a non-root user with USER; consider an explicit UID/GID; avoid sudo. [docker best-practices: USER]
20. Images are immutable snapshots; rebuild regularly (--pull for a fresh base, --no-cache to re-run steps) to pick up security fixes. [docker best-practices: Rebuild your images often]
21. The NVIDIA Container Toolkit is a set of libraries and tools to build and run GPU-accelerated containers (runtime, nvidia-ctk, hooks, nvidia-container-cli, libnvidia-container). [nvidia Overview]
22. Prerequisite: the NVIDIA GPU driver is installed on the host. The tool nvidia-ctk configures Docker (edits /etc/docker/daemon.json), containerd or CRI-O to use the NVIDIA runtime. [nvidia Install]
23. Mechanism: the runtime is a thin wrapper around runC that injects a prestart hook into the OCI spec; the hook calls nvidia-container-cli, which injects the selected GPU devices (and, via libnvidia-container, driver libraries) into the container. [nvidia Architecture]
24. NVIDIA_VISIBLE_DEVICES (or docker --gpus) selects GPUs (indices, UUIDs, all, none); NVIDIA_DRIVER_CAPABILITIES selects which driver libraries are mounted (default utility, compute). [nvidia Specialized]
25. NVIDIA_REQUIRE_CUDA, set by official CUDA images, is a constraint such as cuda>=11.0: if the host driver is too old for that CUDA version, the container does not start. [nvidia Specialized]

## Equations

$$\operatorname{ChainID}(L_0)=\operatorname{DiffID}(L_0),\qquad \operatorname{ChainID}(L_{0..n})=H\!\left(\operatorname{ChainID}(L_{0..n-1})\oplus\operatorname{DiffID}(L_n)\right)$$
$H$ is SHA-256 written as a digest string; $\oplus$ joins two digest strings with one space; $L_{0..n}$ is layers 0 to $n$ applied in order. From OCI config.md.

$$\Delta=\sum_{i:\,d_i\notin\mathcal{C}}s_i$$
Bytes a node must download: sum of sizes $s_i$ of layers whose digest $d_i$ is not in the node's local store $\mathcal{C}$. Our formalisation of "only differences are transferred".

$$T_{\text{cold}}=\frac{\Delta}{B_{\text{pull}}}+\frac{\Delta}{R_{\text{unpack}}}+t_{\text{start}}+\frac{W_{\text{out}}}{B_{\text{obj}}}+\frac{W}{R_{\text{load}}}$$
Toy cold-start model: pull and unpack the missing layers, start the process, download weights stored outside the image ($W_{\text{out}}$, zero if baked in) and load all weights $W$ into memory. Our model; constants invented.

## Worked example (example.py; numbers to quote)

Toy Dockerfile (uncompressed sizes invented): base 130 MB, apt layer 40 MB, requirements.txt 0.001 MB, pip install 2200 MB, weights 1400 MB, src 2 MB; total 3772 MB. A rebuilt RUN step writes new file times, so its layer digest changes (toy assumption); COPY of unchanged files reproduces the same digest.

Part 1:
- good order (src last): first build 6/6 layers, 3772 MB to pull; code change rebuilds 1/6, 2 MB to pull; one requirements line rebuilds 4/6, 2200 MB to pull.
- bad order (src copied before requirements): first 6/6, 3772 MB; code change rebuilds 4/6, 2202 MB to pull; requirements line rebuilds 3/6, 2200 MB.

Part 2 (empty cache, rebuild a month later; package index moves numpy 1.26.4 → 2.1.0, torch 2.3.1 → 2.4.0):
- pinned, build-time file times: 4/6 layers identical (the two RUN layers differ); pinned, fixed file times: 6/6 identical.
- unpinned, build-time times: 4/6; unpinned, fixed times: 5/6, packages changed to numpy 2.1.0, torch 2.4.0.
- base tag moved to a new image: 6/6 layers rebuilt; base pinned by digest: 0/6 rebuilt.

Part 3 (invented: pull 100 MB/s, unpack 200 MB/s, start 1.5 s, object store 150 MB/s, load 1000 MB/s):
- weights baked in: image 3772 MB, pull 37.7 s, unpack 18.9 s, start 1.5, fetch 0, load 1.4, cold start 59.5 s.
- weights outside: image 2372 MB, pull 23.7, unpack 11.9, start 1.5, fetch 9.3, load 1.4, cold start 47.8 s.
- node holding the old image, new code layer only: 2.93 s.
- new weights on a node holding the old image: baked 23.9 s, outside 12.2 s.

## Exercises (with answers)

1. (Understanding) In the good-order Dockerfile, why does editing the source not rebuild the pip layer? Answer: Docker rebuilds a changed layer and everything after it (docker cache/_index). The source is copied last, so only that layer changes; the pip layer is earlier and its cache key (parent plus command string, and the requirements file checksum before it) is unchanged.
2. (Hand calculation) Using the toy speeds, compute the cold start for "weights outside". Answer: 2372/100 = 23.72 s pull; 2372/200 = 11.86 s unpack; 1.5 s start; 1400/150 = 9.33 s fetch; 1400/1000 = 1.4 s load; total 47.81 s, printed as 47.8.
3. (Boundary) You pin the base by digest and every Python package by version. Is the image now bitwise reproducible, and does it fix the GPU stack? Answer: not necessarily. RUN steps can write build-time file times, so layer digests differ unless timestamps are fixed (SOURCE_DATE_EPOCH, reproducible packing per OCI); unpinned apt packages can also drift. Boettiger recommends archiving the built image for a bitwise snapshot. And the kernel and the NVIDIA driver come from the host, not the image; NVIDIA_REQUIRE_CUDA makes the container refuse to start on a driver that is too old.
4. (Method choice) Code changes daily, weights weekly, and new replicas must start fast on fresh nodes. Weights in the image or outside? Answer: outside (or in their own layer that rarely changes): in the toy a fresh node starts in 47.8 s instead of 59.5 s, and a weight update on a node with the old image costs 12.2 s instead of 23.9 s. Baking in gives one immutable, digest-addressed artifact that cannot drift from the code; that is the trade.
5. (Understanding) Why does OCI define ChainID instead of identifying a stack by its top layer's DiffID? Answer: a changeset only means something on top of the layers below it; the DiffID of the top layer alone cannot distinguish C applied to A|B from C applied elsewhere. Hashing the parent's ChainID with the new DiffID makes the identifier depend on the whole ordered stack.

## Chinese terminology

| English | Chinese |
|---|---|
| container | 容器 |
| container image | 容器镜像 |
| layer | 层（镜像层） |
| base image | 基础镜像 |
| Dockerfile instruction | Dockerfile 指令 |
| build cache / cache invalidation | 构建缓存 / 缓存失效 |
| content-addressable | 内容寻址 |
| digest | 摘要（摘要值） |
| manifest / index / config | 清单 / 索引 / 配置 |
| descriptor | 描述符 |
| changeset | 变更集 |
| whiteout file | 白化文件（whiteout） |
| DiffID / ChainID / ImageID | DiffID / ChainID / ImageID |
| tag (mutable) | 标签（可变） |
| pinning | 锁定版本（钉住） |
| reproducible build | 可复现构建 |
| registry | 镜像仓库 |
| pull / push | 拉取 / 推送 |
| cold start | 冷启动 |
| host kernel | 宿主机内核 |
| virtual machine | 虚拟机 |
| multi-stage build | 多阶段构建 |
| non-root user | 非 root 用户 |
| attack surface | 攻击面 |
| driver | 驱动程序 |
| prestart hook | 启动前钩子 |
| code rot | 代码腐化 |
| dependency hell | 依赖地狱 |

## Pitfalls for the writer

- Boettiger is a 2014 preprint about research reproducibility with R; his tool details (boot2docker, AUFS, 64-bit only) are dated. Use him for the reasoning, not for current tooling.
- "Builds are not bitwise identical" is Boettiger's point; the toy file-time rule is our assumption, motivated by Docker's SOURCE_DATE_EPOCH note and OCI's "pack reproducibly" advice. Label it.
- The NVIDIA docs are dated snapshots of a "latest" site (install page pins 1.19.1); one page (2026-08-26) mentions a 1.20.0 change, which this article does not use.
- Weights inside vs outside: no source read gives a recommendation. Present it as a trade-off computed by the toy, not as a rule.
- Do not claim containers are a security boundary equal to a VM; the sources read only say they share the host kernel and give hardening advice (non-root, minimal base).
- Sizes in the toy are uncompressed; registries usually store compressed layers (OCI +gzip/+zstd types).
