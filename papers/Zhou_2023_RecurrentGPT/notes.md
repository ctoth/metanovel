# RecurrentGPT: Interactive Generation of (Arbitrarily) Long Text

**Authors:** Wangchunshu Zhou, Yuchen Eleanor Jiang, Peng Cui, Tiannan Wang, Zhenxin Xiao, Yifan Hou, Ryan Cotterell, Mrinmaya Sachan
**Year:** 2023
**Venue:** arXiv preprint (under review)
**DOI/URL:** https://arxiv.org/abs/2305.13304

## One-Sentence Summary
RecurrentGPT provides a prompt-engineering framework that simulates LSTM recurrence using natural language building blocks (content, plan, short-term memory, long-term memory) to enable LLMs to generate arbitrarily long texts paragraph-by-paragraph with human-editable state.

## Problem Addressed
Transformer-based LLMs have a fixed context window that prevents them from generating arbitrarily long texts (e.g., novels). Vanilla LLMs degrade into repetitive or incoherent content after a few hundred tokens. Existing long-text approaches (RE3, DOC) fix outlines upfront, constraining plot and length, and don't support interactive human-AI collaboration.

## Key Contributions
- RecurrentGPT: a language-based simulacrum of LSTM recurrence that works purely through prompting (no architectural changes to the LLM)
- Demonstrates generation of texts spanning thousands of tokens (3000-6000 words) while maintaining coherence
- Introduces "AI as Contents" (AIAC) paradigm: using RecurrentGPT as personalized interactive fiction that directly interacts with consumers rather than being a tool for content creators
- Shows RecurrentGPT works as both an autonomous generator and an interactive writing assistant with human-in-the-loop
- Provides a Gradio-based web demo and open-source code at https://github.com/aiwaves-cn/RecurrentGPT

## Methodology

RecurrentGPT simulates an LSTM's recurrence mechanism using natural language components managed by prompt engineering. At each timestep $t$:

1. **Input**: Previous output content $o_t$, chosen plan $x_t$, short-term memory $h_t$, long-term memory $c_t$
2. **LLM processes** all inputs via a prompt template $\mathcal{P}$
3. **Output**: New content paragraph $o_{t+1}$, multiple candidate plans $x_{t+1}^i$ (3 options), updated short-term memory $h_{t+1}$, updated long-term memory $c_{t+1}$
4. Human (or human simulator) selects one plan from candidates (or writes their own)
5. Process repeats for next timestep

### Building Blocks (LSTM Analogy)

| LSTM Component | RecurrentGPT Analog | Format | Size |
|---|---|---|---|
| Input vector $x_t$ | Chosen plan | Natural language | 3-5 sentences |
| Output vector $o_t$ | Generated content paragraph | Natural language | 200-400 words |
| Hidden state $h_t$ | Short-term memory | Natural language | 10-20 sentences |
| Cell state $c_t$ | Long-term memory | VectorDB of paragraph embeddings | Unbounded (stored on disk) |

### Long-Term Memory Implementation
- Each generated paragraph is embedded using sentence-transformers [14]
- Stored in a VectorDB (stored on disk, not GPU memory)
- At each timestep, the input plan is used as query for semantic search
- Top-k most relevant past paragraphs retrieved and included in prompt
- Enables RecurrentGPT to recall relevant context from arbitrarily far back

### Short-Term Memory Implementation
- A paragraph of text (10-20 sentences) summarizing key recent information
- Updated by the LLM at each timestep: discard no-longer-relevant info, add new key info
- Length controlled to always fit in context window
- Bridges recent context that may not be in the immediate previous paragraph

### Human Simulator
- For autonomous generation, a prompt-based "human simulator" selects among the 3 candidate plans
- Enables fully automatic long text generation without human intervention

## Key Equations

$$o_{t+1}, h_{t+1}, c_{t+1} = \text{LSTM}(x_{t+1}, h_t, c_t, \theta) \tag{1}$$

Where $\theta$ denotes model parameters, $x_{t+1}$ equals $o_t$, and $h_t$, $c_t$ are long/short-term memories.

By analogy, the RecurrentGPT recurrence:

$$o_{t+1}, x_{t+1}, h_{t+1}, c_{t+1} = \text{RecurrentGPT}(o_t, x_t, h_t, c_t, \theta, \mathcal{P}) \tag{2}$$

Where $o_t, x_t, h_t, c_t$ are content, plan, short-term memory, and long-term memory in natural language. Note: $x_{t+1} \neq o_t$ (plan is generated separately from content, unlike LSTM where input equals previous output).

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Content paragraph length | - | words | ~200-400 | - | "around 20 sentences" per prompt instruction |
| Short-term memory length | $h_t$ | sentences | 10-20 | - | Controlled to fit in context; updated each step |
| Long-term memory | $c_t$ | embeddings | - | unbounded | VectorDB on disk, grows with each paragraph |
| Candidate plans per step | - | count | 3 | - | LLM generates 3 candidate plans per timestep |
| Plan length | $x_t$ | sentences | ~5 | 3-5 | "around 5 sentences" per plan instruction |
| Updated memory max | - | words | <500 | - | "should never contain over 500 words" |
| Novel length (medium) | - | words | ~3000 | - | Horror, mystery, thriller genres |
| Novel length (long) | - | words | ~6000 | - | Sci-fi, romance, fantasy genres |
| Embedding model | - | - | sentence-transformers | - | Sentence-BERT [14] |
| Backbone LLM | - | - | ChatGPT (GPT-3.5-turbo) | - | Also tested with GPT-4 |

## Implementation Details

### Prompt Template (Appendix A, page 13)
The prompt instructs the LLM to:
1. **Output Paragraph**: Write the next paragraph (~20 sentences) following the input instruction
2. **Output Memory**: First explain which sentences in input memory are no longer necessary and why, then write updated memory (10-20 sentences, <500 words, key info only)
3. **Output Instruction**: Write 3 different possible instructions for the next paragraph (~5 sentences each), each being "a possible interesting continuation"

The prompt also includes:
- Input Memory (current short-term memory)
- Input Paragraph (previous generated paragraph)
- Input Instruction (chosen plan)
- Input Related Paragraphs (retrieved from long-term memory)

### Initialization
- User provides: topic, genre, background information
- Optionally: initial short-term memory and initial plan
- RecurrentGPT generates the first paragraph and first set of candidate plans

### Interactive Writing Assistant Mode
- Human writer chooses topic and outline
- RecurrentGPT generates first paragraphs and candidate plans
- Writer selects plans, edits them, or writes their own
- Writer can also edit the short-term memory and content directly

### Interactive Fiction Mode
- Shift to first-person perspective for immersion
- Plans involve important choices for the main character
- Players select from generated plans or write their own actions

### Edge Cases
- When long-term memory cannot fit in context: semantic search retrieves only the most relevant past paragraphs
- Short-term memory is deliberately kept within context-size bounds by the update mechanism
- If all 3 generated plans are inappropriate, humans can write their own plan

## Figures of Interest
- **Fig 1 (page 2):** Full architecture diagram showing the recurrent flow between timesteps, with all components (content, plan, short-term memory, long-term memory, candidate plans, human/simulator selection)
- **Fig 2 (page 7):** Qualitative examples of RecurrentGPT as interactive writing assistant (3rd person, plan selection) and interactive fiction (1st person, choice-based)
- **Fig 3 (page 13):** The actual prompt template used for the backbone LLM
- **Fig 4 (page 13):** Screenshot of the Gradio-based web demo

## Results Summary

### Main Results (Table 1, page 6)
Pairwise human evaluation on 20 novels per genre, 3 annotators each, $p < 0.05$:

**Long novels (~6000 words):**
| Comparison | Sci-Fi Int/Coh | Romance Int/Coh | Fantasy Int/Coh |
|---|---|---|---|
| RecurrentGPT vs Rolling-ChatGPT | 94.7/86.5 vs 7.8/14.3 | 91.4/84.8 vs 9.0/18.2 | 95.9/85.1 vs 6.5/13.7 |
| RecurrentGPT vs RE3 | 68.3/65.7 vs 31.9/28.5 | 71.4/69.2 vs 28.1/25.3 | 63.8/62.0 vs 35.1/33.8 |
| RecurrentGPT vs DOC | 66.1/59.3 vs 30.7/38.1 | 77.2/63.4 vs 25.3/29.8 | 61.0/56.5 vs 31.2/40.3 |

**Medium novels (~3000 words):**
| Comparison | Horror Int/Coh | Mystery Int/Coh | Thriller Int/Coh |
|---|---|---|---|
| RecurrentGPT vs Rolling-ChatGPT | 88.3/84.9 vs 13.5/17.1 | 87.1/82.0 vs 14.5/20.1 | 91.5/82.7 vs 11.9/17.7 |
| RecurrentGPT vs RE3 | 64.1/64.5 vs 34.6/30.2 | 66.8/63.2 vs 27.9/28.8 | 61.0/61.4 vs 38.3/37.9 |
| RecurrentGPT vs DOC | 65.8/60.7 vs 29.1/39.7 | 72.1/66.8 vs 27.2/25.6 | 60.2/58.1 vs 33.8/37.0 |

### Ablation Study (Table 2, page 8)
On ~6000 word novels (Sci-Fi and Fantasy):

| Variant | Sci-Fi Int/Coh | Fantasy Int/Coh |
|---|---|---|
| RecurrentGPT (full) | 58.9/65.1 | 55.3/64.1 |
| w/o Short-term memory | 44.2/31.0 | 47.7/33.5 |
| w/o Long-term memory | 51.4/71.3 (!) | 57.5/68.9 (!) |
| RecurrentGPT w/ GPT-4 | 73.4/64.9 | 71.7/70.5 |

Key findings:
- Short-term memory mainly contributes to **coherence** (removing it drops coherence dramatically)
- Long-term memory contributes more to **coherence** than **interestingness**
- GPT-4 backbone drastically improves both metrics (especially interestingness)

## Limitations
- Only evaluated on texts up to ~5000-6000 words; qualitative/quantitative evaluation of very long texts is "prohibitively hard"
- Only works with powerful backbone LLMs (ChatGPT, GPT-4); weaker models are insufficient
- User study for interactive writing assistant and interactive fiction is small-scale
- Sometimes produces less consistent content and low-quality plan options
- No formal evaluation of the long-term memory retrieval quality

## Testable Properties
- Short-term memory length must stay within 10-20 sentences / <500 words after each update
- Each timestep must produce exactly 3 candidate plans
- Content paragraphs should be approximately 200-400 words (~20 sentences)
- Removing short-term memory should significantly decrease coherence (validated by ablation)
- Using a more powerful backbone LLM should improve both interestingness and coherence (validated by GPT-4 ablation)
- Long-term memory grows monotonically (one embedding added per timestep, never deleted)
- Semantic search on long-term memory should return paragraphs relevant to the current plan

## Relevance to Project
RecurrentGPT is directly relevant to metanovel's story generation architecture. The key design pattern -- decomposing generation into paragraph-level timesteps with explicit plan, short-term memory, and long-term memory components -- provides a concrete, tested architecture for maintaining narrative coherence across long texts. The plan-selection mechanism (3 candidates + human choice) maps naturally to multi-agent narrative planning where different agents could propose different continuation plans. The VectorDB-based long-term memory is a practical solution for maintaining story context beyond the LLM's context window. The interactive fiction mode demonstrates how the same architecture can produce choose-your-own-adventure narratives.

## Open Questions
- [ ] How does performance degrade beyond 6000 words? The paper only tests up to that length.
- [ ] What embedding model works best for the long-term memory VectorDB? Only sentence-BERT tested.
- [ ] How to optimize the number of retrieved paragraphs from long-term memory (top-k)?
- [ ] Could the short-term memory update mechanism be improved with explicit instructions about what to track (character state, plot threads, etc.)?
- [ ] Would hierarchical planning (chapter-level + paragraph-level) improve over flat paragraph-by-paragraph generation?
- [ ] How does the human simulator prompt perform compared to actual human selection at scale?

## Related Work Worth Reading
- Yang et al. [15] - RE3: Generating longer stories with recursive reprompting and revision (EMNLP 2022) -- hierarchical baseline used for comparison
- Yang et al. [16] - DOC: Improving long story coherence with detailed outline control -- state-of-the-art baseline
- Fan et al. [25] - Hierarchical neural story generation (ACL 2018) -- foundational hierarchical approach
- Coenen et al. [32] - Wordcraft: a human-AI collaborative editor for story writing -- relevant for interactive writing
- Goldfarb-Tarrant et al. [34] - Plan, write, and revise: an interactive system for open-domain story generation

## Collection Cross-References

### Already in Collection
- **Wang_2023_EIPEText** - Cited implicitly through the plan-and-write paradigm; RecurrentGPT extends this by making planning dynamic and recurrent rather than fixed upfront
- **Wang_2024_DOME** - Shares the dynamic planning approach; DOME's Dynamic Hierarchical Outline mechanism is conceptually similar to RecurrentGPT's step-by-step plan generation, but adds knowledge graph memory instead of VectorDB

### Now in Collection (previously listed as leads)
- **Yang_2022_Re3** -- RE3: Generating longer stories with recursive reprompting and revision (EMNLP 2022). Modular pipeline (Plan, Draft, Rewrite, Edit) for 2000-2500 word stories. RecurrentGPT outperforms RE3 on interestingness and coherence, demonstrating that dynamic step-by-step planning with memory beats RE3's fixed-outline approach.

### Now in Collection (previously listed as leads)
- [[Yang_2023_DOC]] — outline-based story coherence, key baseline; DOC's fixed hierarchical outline approach is outperformed by RecurrentGPT's dynamic step-by-step planning with memory on both interestingness and coherence

### New Leads (Not Yet in Collection)
- Coenen et al. [32] - Wordcraft: "A human-AI collaborative editor for story writing" (2021) - human-AI writing collaboration patterns
- Goldfarb-Tarrant et al. [34] - "Plan, write, and revise: an interactive system for open-domain story generation" (2019) - interactive plan-revise paradigm

### Supersedes or Recontextualizes
- Extends the plan-then-write paradigm (represented in collection by Wang_2023_EIPEText and Wang_2024_DOME) by making planning recurrent and interactive rather than fixed upfront, demonstrating that dynamic step-by-step planning with memory outperforms static outline-first approaches
