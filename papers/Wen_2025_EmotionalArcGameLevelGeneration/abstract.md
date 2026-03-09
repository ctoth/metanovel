# Abstract

## Original Text (Verbatim)

The emotional arc is a universal narrative structure underlying stories across cultures and media--an idea central to structuralist narratology, often encapsulated in the phrase "all stories are one story." We present a framework for procedural game narrative generation that incorporates emotional arcs as a structural backbone for both story progression and gameplay dynamics. Leveraging established narratological theories and large-scale empirical analyses, we focus on two core emotional patterns--Rise and Fall--to guide the generation of branching story graphs. Each story node is automatically populated with characters, items, and gameplay-relevant attributes (e.g., health, attack), with difficulty adjusted according to the emotional trajectory. Implemented in a prototype action role-playing game (ARPG), our system demonstrates how emotional arcs can be operationalized using large language models (LLMs) and adaptive entity generation. Evaluation through player ratings, interviews, and sentiment analysis shows that emotional arc integration significantly enhances engagement, narrative coherence, and emotional impact. These results highlight the potential of emotionally structured procedural generation for advancing interactive storytelling for games.

---

## Our Interpretation

This paper tackles the problem that LLM-generated game narratives lack global emotional structure -- they may be locally coherent but don't follow meaningful emotional trajectories across the full story. The key finding is that embedding Reagan et al.'s six canonical emotional arcs (combinations of Rise and Fall) as structural labels on a branching story DAG, then using targeted prompts to inject emotional tone and adjust gameplay difficulty, produces significantly more enjoyable game experiences (p=0.016) that players can perceive as emotionally structured 81% of the time. For story generation systems, this validates that emotional arcs can serve as an effective high-level planning constraint -- labeling story beats as Rise or Fall before generating content is a lightweight mechanism for achieving global emotional coherence.
