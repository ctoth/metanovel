# LongWriter: Unleashing 10,000+ Word Generation from Long Context LLMs

**Authors:** Yushi Bai, Jiajie Zhang, Xin Lv, Linzhi Zheng, Siqi Zhu, Lei Hou, Yuxiao Dong, Jie Tang, Juanzi Li
**Year:** 2024
**Venue:** arXiv preprint (arXiv:2408.07055)
**Institutions:** Tsinghua University, Zhipu AI

## One-Sentence Summary
Demonstrates that LLM output length is bounded by SFT training data distribution (not context window), introduces AgentWrite to generate 20K+ word outputs via plan-then-serial-write decomposition, and constructs LongWriter-6k dataset enabling 9B models to match GPT-4o on ultra-long generation after SFT+DPO training.

## Key Contributions
1. **Root cause analysis**: Maximum generation length is bounded by the longest outputs in SFT data, not by context window size
2. **AgentWrite**: Agent-based pipeline that decomposes long writing into plan + serial paragraph generation, extending any LLM from ~2K to ~20K words
3. **LongWriter-6k**: 6,000 SFT examples with 2K-32K word outputs for training long-output models
4. **LongBench-Write**: Benchmark with 120 prompts across 7 output types with explicit length requirements and dual length/quality evaluation
5. **LongWriter-9B-DPO**: 9B model achieving state-of-the-art on ultra-long generation, tying GPT-4o in human evaluation
