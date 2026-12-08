<div align="center">

# AegisContext

**Proactive Context Relief, Consumer-GPU Sparse MoE Tuning, and Hybrid FinOps for Long-Horizon Coding Agents**

[English README](README.md) · [中文版 README](README_ZH.md) · [Promotion & Launch Kit](PROMOTION_KIT.md)

[![Papers](https://img.shields.io/badge/Papers-2%20Bilingual%20ArXiv%20Preprints-blue)](#the-two-paper-system)
[![Format](https://img.shields.io/badge/LaTeX-arXiv%20Standard%20(EN%20%2B%20ZH)-green)](#repository-structure)
[![License](https://img.shields.io/badge/License-CC--BY--4.0%20%2F%20MIT-lightgrey)](LICENSE)

</div>

---

## Why AegisContext? (The Strategy First)

Running autonomous coding agents across hundreds of steps hits two walls:
1. **On Cloud APIs**: Context windows silently balloon past 300K–500K tokens, driving up unit output cost, causing prefix-cache jitter, and flattening reasoning depth.
2. **On Consumer Laptops (8 GB VRAM)**: Naive hardware knobs (cranking CPU threads, pinning tables in RAM, or pushing speculative depth too high) cause severe throughput collapse, while unconstrained prompts still suffer context rot.

**AegisContext** is an open-source, two-paper empirical research system proposing a **weight-free, two-layer governance strategy**:

- **Layer 1 — Protocol-Level Proactive Context Relief (Semantic Virtual Memory)**:
  - *Hierarchical Rule Slimming & Tool Schema Compression* (cutting redundant instructions and tool bloat by 16.9%–44.1% without breaking KV prefixes).
  - *Tiered Watermark Gating & Clean-Boundary Deferred Compaction* (proactively offloading verbose tool outputs to disk with short handles, deferring hard compaction until clean task boundaries).
  - *Prefix-Safe Tail BM25 Micro-Recall* (pulling archived evidence back at the tail only when needed, preserving Prefix Cache hits).
- **Layer 2 — Evidence-Driven Edge Inference Tuning & Hybrid FinOps**:
  - *Single-Variable Consumer-GPU Ablation* on an 8 GB VRAM / 32 GB RAM dual-CCD laptop (`FP8 KV` + `512 MiB` VRAM reserve + `2048 MiB` host-RAM session parking → **108.46 tok/s** `n=2` mean, **127.5 tok/s** peak, **967.8 tok/s** flat prefill at 73.6K tokens; rejecting Spec-4, K8V4, RAM-pinned PLE, and 16-worker oversubscription).
  - *Local-Heavy / Cloud-Finishing Hybrid Workflow*: run ~90% of exploratory multi-hundred-step coding locally at near-zero marginal power cost (~0.03 USD/marathon `[EXTRAPOLATED]`, zero HTTP 429s), and invoke cloud models off-peak for final repository hygiene and bootstrapping.

---

## The Two-Paper System (Standalone Yet Unified)

Both papers are **self-contained ArXiv-standard preprints** provided in **both English and Chinese** (`arxiv.sty` LaTeX + Markdown), anonymized for open release.

| Study | Scope & Constraint | Core Empirical Findings | ArXiv EN | ArXiv ZH |
| :--- | :--- | :--- | :---: | :---: |
| **Series I** (`paper1-cloud-api-governance`) | Cloud API-only coding agent (7-day field study, `n = 2,412` eligible billing records, 11 trace snapshots) | Unit output cost drops **-45.9%** (`p < 0.0001`), depth-controlled savings **-37.7% to -46.7%**; negative evidence that prompt slimming alone cannot stop decay past 300K tokens | [LaTeX](paper1-cloud-api-governance/arxiv-en/main.tex) | [LaTeX](paper1-cloud-api-governance/arxiv-zh/main.tex) · [MD](paper1-cloud-api-governance/arxiv-zh/paper1_zh.md) |
| **Series II** (`paper2-local-edge-moe`) | Single 8 GB VRAM / 32 GB RAM laptop running a 224-expert pruned sparse MoE (35B/3B) + local relief gateway | `FP8 KV + 512 MiB reserve + 2 GB RAM park` reaches **108.46 tok/s** (`+8.4%`, `n=2`), flat **967.8 tok/s** prefill at 73.6K; **6/6** objective & 26.7K needle pass; gateway cuts per-100-step shadow cost by **41.8%** `[EXTRAPOLATED]` | [LaTeX](paper2-local-edge-moe/arxiv-en/main.tex) | [LaTeX](paper2-local-edge-moe/arxiv-zh/main.tex) · [MD](paper2-local-edge-moe/arxiv-zh/paper2_zh.md) |

---

## Repository Structure

```text
AegisContext/
├── README.md                          # English overview (this file)
├── README_ZH.md                       # Chinese overview
├── PROMOTION_KIT.md                   # Strategy-focused launch copy + L8 Self-Review
├── LICENSE                            # CC-BY-4.0 (papers) / MIT (scripts)
├── .github/workflows/build-papers.yml # Automated ArXiv LaTeX PDF compilation
├── paper1-cloud-api-governance/
│   ├── arxiv-en/                      # English ArXiv LaTeX source + figures + bib
│   ├── arxiv-zh/                      # Chinese XeLaTeX ArXiv source + Markdown
│   └── anc/                           # Anonymized billing aggregates & recompute script
└── paper2-local-edge-moe/
    ├── arxiv-en/                      # English ArXiv LaTeX source + bib
    └── arxiv-zh/                      # Chinese XeLaTeX ArXiv source + Markdown
```

---

## Conservative Reporting & Explicit Bounds

We intentionally avoid hype and report negative results alongside positive gains:
- **Series I** bundles four mechanisms deployed concurrently (limiting per-mechanism causal isolation) and covers a single developer's 7-day workload.
- **Series II** uses small per-arm samples (`n = 1` single-variable ablations, `n = 2` final verification) on one specific hardware configuration (8 GB `sm_89` GPU + dual-CCD 16-core CPU), includes an asymmetric-start cloud comparison, and explicitly reports parametric citation-metadata drift on pruned 4-bit weights.
- All financial and electricity extrapolations are marked `[EXTRAPOLATED]`.

## Building the ArXiv Sources

```bash
# English Paper I or Paper II (pdfLaTeX + BibTeX)
cd paper2-local-edge-moe/arxiv-en
pdflatex main.tex && bibtex main && pdflatex main.tex && pdflatex main.tex

# Chinese Paper I or Paper II (XeLaTeX + ctex)
cd paper2-local-edge-moe/arxiv-zh
xelatex main.tex && xelatex main.tex
```

## Citation

```bibtex
@techreport{aegiscontext2026series,
  title       = {AegisContext: Proactive Context Relief, Consumer-GPU Sparse MoE Tuning, and Hybrid FinOps for Long-Horizon Coding Agents},
  author      = {{AegisContext Empirical Systems Group}},
  year        = {2026},
  url         = {https://github.com/yanyu03/AegisContext}
}
```
