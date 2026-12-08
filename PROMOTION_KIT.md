# AegisContext — Community Launch & Promotion Kit (Strategy-First, Conservative)

> **Pre-Publication Engineering Lock (L8 External Review)**
> Before posting to Hacker News, Reddit (`r/LocalLLaMA`), X/Twitter, Zhihu, or V2EX, here are the **3 claims most likely to be challenged or overturned** by critical readers — address them proactively in comments:
> 1. **Series II ablation variance (`n=1` per arm, `n=2` final verification)**: Critics will rightly point out that single-run laptop benchmarks can fluctuate by 5%–10% due to Windows background tasks or thermal throttling (indeed, one stacked arm dipped ~10% during a background spike). *Honest response*: Frame the numbers as single-machine directional evidence on an 8 GB `sm_89` laptop, not universal hardware constants, and invite community replication.
> 2. **Series I concurrent deployment (no per-mechanism ablation)**: Critics will note that all four cloud governance mechanisms (rule slimming, output truncation, watermark handoff, permissions) shipped together, so the `-45.9%` unit cost drop cannot be strictly partitioned across mechanisms. *Honest response*: Acknowledge this upfront — it is already stated in the abstract and threats to validity.
> 3. **Series II local vs. cloud step count (449 vs. 60 steps)**: Readers may misread 60 vs. 449 steps as a direct intelligence gap or speed race. *Honest response*: Emphasize that the local model built the full-stack app from scratch across 33 interactive turns, whereas the cloud model rebuilt from the finished local checkpoint — the real takeaway is that the cloud model reused the local business logic with zero logic edits while excelling at repository hygiene.

---

## 1. Hacker News (`Show HN`) Draft

**Title**:
`Show HN: AegisContext – Two open-source empirical papers on proactive context relief & 8GB VRAM MoE tuning for coding agents`

**Body**:
We open-sourced two companion, anonymized ArXiv-style preprints (English + Chinese LaTeX) documenting our strategy for running multi-hundred-step coding agents without a GPU cluster or runaway API bills:

- **Paper I (Cloud API-only governance, n=2,412 billing records)**: Combining rule slimming, 80-line/8KiB tool truncation, and checkpoint-based proactive context relief cut unit output cost by 45.9% (and 37.7%–46.7% within identical depth bands). Crucially, above 300K tokens prompt slimming alone failed to stop reasoning decay — showing why proactive handoff/relief matters.
- **Paper II (Single 8 GB RTX 4060 laptop, 35B/3B sparse MoE pruned to 224 experts)**: Single-variable ablations turned up several counter-intuitive findings: scaling CPU workers from 8 to 16 on a dual-CCD laptop collapsed speed to 29 tok/s; pinning lookup tables in RAM dropped it to 65 tok/s; MTP spec depth 4 was slower than depth 3. Meanwhile, FP8 KV + lowering VRAM reserve from 1024 to 512 MiB + 2 GB RAM conversation parking reached 108.46 tok/s (n=2), 127.5 tok/s peak, and flat 967.8 tok/s prefill at 73.6K tokens.

The practical strategy we landed on is **local-heavy / cloud-finishing**: let the governed local MoE grind through 90% of exploratory coding (zero 429s, pennies in power), then run a short off-peak cloud pass for final repo hygiene and bootstrap scripts.

We kept the tone conservative and listed all negative results, small-sample caveats, and citation-metadata drift on 4-bit pruned weights. Feedback and replications on other consumer GPUs are very welcome.

Repo: `https://github.com/yanyu03/AegisContext`

---

## 2. Reddit (`r/LocalLLaMA`) Draft

**Title**:
`[Empirical Writeup] Pushing a 35B/3B pruned MoE to 108 tok/s + 73K flat prefill on an 8GB laptop GPU — and what actually hurt performance (2 open-source bilingual papers)`

**Key Bullets**:
- **What worked on 8 GB VRAM (`sm_89`)**: `--vram-reserve-mib 512` (`+6.5 tok/s`, expert cache hit `82.2% → 86.8%`), `--kv fp8` (`+4.3 tok/s`, passed 26.7K 3-needle recall at `92.1 tok/s`), `--conversation-cache-mib 2048` (zero decode penalty, protects main KV from side requests).
- **What backfired (negative results)**: `--pool-workers 16` on dual-CCD 16-core CPU (`29.08 tok/s` — starved CUDA host thread), `--ple-io ram` (`65.36 tok/s` — `VirtualLock` squeezed page cache), `--spec 4` (`-2.2%` vs Spec 3), `--kv k8v4` (`-1.1%`).
- **Strategy**: Pairing engine tuning with **protocol-level proactive context relief** (offloading old tool outputs to disk + clean-boundary deferred compaction) keeps average prompt size at `38.2K` instead of letting it balloon to `89.2K+`, cutting per-100-step shadow cost by `41.8%`.

---

## 3. 中文社区（知乎 / V2EX / 微信公众号）宣发稿

**标题**：
`不买算力卡、不烧云端账单：我们把「长程编程智能体前向泄压 + 8G 显存稀疏 MoE 极限调优」双篇中英论文开源了（AegisContext）`

**核心导语（重策略、轻吹嘘）**：
过去两周，我们围绕独立开发者跑多百步编程 Agent 的两个真实痛点——“云端 300K+ 长窗账单爆炸与晚高峰 429”和“8G 显存笔记本本地跑 MoE 到底能扛多少活”——做了一套两阶段实证研究，现以 **AegisContext** 为名开源双篇 ArXiv 规范论文（中英双语 LaTeX + Markdown 全量脱敏）。

**最值得同行直接抄作业的 3 条策略**：
1. **协议层“硬盘前向泄压”不是 RAG，而是语义级虚拟内存**：超过 300K 窗口后，光靠写短系统提示词救不了推理深度；必须按真实 Token 水位做 L1/L2 龄期观察掩蔽 + L3 干净任务边界延迟压缩 + 尾部 BM25 微召回（零前缀破坏）。云端实测降本 `45.9%`，本地实测把步均上下文稳在 `38.2K`（每百步影子成本比 1M 无压缩低 `41.8%`）。
2. **8 GB 显存调优的反直觉踩坑清单**：盲目把 16 核双 CCD 线程拉满会直接雪崩到 `29 tok/s`，强锁查表内存掉到 `65 tok/s`，投机深度拉到 4 反而慢 2%；真正正收益的是压低显存保留线（`1024 → 512 MiB`）喂给热专家缓存 + `FP8 KV` + `2 GB` 内存会话停泊，实测 `n=2` 均值 **`108.46 tok/s`**，73.6K 冷预填充线性保持 **`967.8 tok/s`** 且不爆显存。
3. **“本地主力施工 + 云端错峰收口”混编范式**：449 步全栈探索全交给本地（零 429，电费约两毛钱 `[EXTRAPOLATED]`，核心业务逻辑经云端复审零修改），最后花 1 块多钱让云端错峰做一次目录清理、全量初始化脚本与边界审计。

文中同样坦诚披露了单机小样本波动、4-bit 剪枝模型长尾文献元数据漂移等真实局限，欢迎大家在 GitHub 提 Issue 交流或在其他消费级显卡上复现。

开源地址：`https://github.com/yanyu03/AegisContext`
