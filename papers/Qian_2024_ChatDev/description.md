# ChatDev: Communicative Agents for Software Development

**Authors:** Chen Qian, Wei Liu, Hongzhang Liu, Nuo Chen, Yufan Dang, Jiahao Li, Cheng Yang, Weize Chen, Yusheng Su, Xin Cong, Juyuan Xu, Dahai Li, Zhiyuan Liu, Maosong Sun
**Year:** 2024 (submitted 2023)
**Venue:** ACL 2024
**Paper:** https://arxiv.org/abs/2307.07924

## One-Line Summary

A multi-agent framework for software development where specialized LLM agents collaborate through a "chat chain" of sequential two-agent dialogues across design, coding, and testing phases, using communicative dehallucination to reduce LLM errors.

## Key Contribution

ChatDev demonstrates that decomposing complex tasks into a chain of focused two-agent conversations — each with role-specialized prompts, structured communication formats, and explicit termination signals — dramatically outperforms both single-agent and less-structured multi-agent approaches, achieving 0.88 executability vs 0.41 for the next best baseline. The chat chain architecture and communicative dehallucination mechanism are the primary innovations.

## Relevance to Metanovel

HIGH. The chat chain pattern (sequential pairwise agent dialogues with solution handoff), role-playing communication via inception prompting, two-tier memory architecture, and phase-based quality assurance are all directly transferable to multi-agent story generation. The paper provides the strongest evidence in the collection for preferring pairwise agent interactions over group discussions, and its phase decomposition (design → coding → testing) maps cleanly to narrative planning → writing → revision workflows.
