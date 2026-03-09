# LongWriter: Implementation Notes

## Core Finding: Output Length is Bounded by SFT Data

The maximum generation length of any LLM is **inherently bounded by the maximum output length in its SFT dataset**. "One can only speak as long as one has read."

- All tested models (GPT-4o, Claude 3.5 Sonnet, Llama, Mistral, GLM) cap at ~2K words regardless of context window size (up to 200K tokens)
- Controlled experiment: filtering GLM-4-9B SFT data to max output lengths of 500, 1000, 2000 words produces models with max output ~600, 900, 1800 words respectively
- This limitation **cannot** be overcome by LLM-synthesized training data or iterative SFT, since generated data also obeys the same length ceiling

## AgentWrite Pipeline (Divide-and-Conquer)

Two-step agent pipeline that enables off-the-shelf LLMs to generate 20K+ word outputs:

### Step I: Plan
Given a user instruction, the LLM outputs a writing plan -- an outline where each entry is one paragraph with:
- **Main Point**: detailed description of paragraph content
- **Word Count Requirement**: target length (200-1000 words per paragraph)

Prompt (paraphrased):
```
Break down this long-form writing instruction into multiple subtasks.
Each subtask = one paragraph, with main points + word count.
Paragraph word count: min 200, max 1000.
All subtasks must cover entire content of the instruction.
```

### Step II: Write
Serial execution -- for the n-th paragraph, the model receives:
1. Original user instruction
2. Full writing plan from Step I
3. All previously generated (n-1) paragraphs
4. The specific plan for paragraph n

**Critical**: Serial (not parallel) generation is essential. The "+Parallel" variant (generating all paragraphs independently) drops Coherence by -6% compared to serial.

### AgentWrite Validation Results
- Extends GPT-4o from ~2K max to ~20K words on LongWrite-Ruler
- On LongBench-Write: S_l (length score) jumps from 65.3 to 86.6; S_q (quality) stays ~91.6
- AgentWrite improves Breadth and Depth (+5%) but slightly decreases Coherence and Clarity (-2%)
- Minor repetitions observed: model restates content from previous paragraphs or provides unnecessary summarization

## LongWriter-6k Dataset Construction

### Source Selection
- 3,000 instructions from GLM-4's SFT data (mostly Chinese)
- 3,000 instructions from WildChat-1M (public ChatGPT/GPT-4 user conversations, mostly English)
- Automatic selection via GPT-4o using a prompt that identifies instructions requiring 2000+ word responses
- Rule-based filtering removes toxic instructions and data scraping requests
- Manual verification confirms >95% genuinely require multi-thousand-word responses

### Generation
- Run AgentWrite with GPT-4o on all 6,000 instructions
- Post-processing: filter outputs that are too short + cases where planning produced too many steps (causing model crashes)
- Only ~0.2% filtered out
- Clean up irrelevant identifiers ("paragraph 1", "paragraph 2") from output

### Dataset Stats
- Output lengths: 2K to 32K words, relatively evenly distributed between 2K-16K
- Fewer than 100 data points above 20K words (identified as a limitation)
- Combined with 180K general SFT data from GLM-4 for training

## Model Training

### Supervised Fine-Tuning
- Base models: GLM-4-9B and Llama-3.1-8B
- Context window: up to 128K tokens via packing
- Loss weighting strategy: average loss by sequence (not by token) -- if averaged by token, short outputs would contribute disproportionately less per-token loss, biasing toward longer outputs
- Packing length: 32K tokens per batch, learning rate 1e-5, batch size 8, 4 epochs

### DPO Alignment
- DPO data from GLM-4's chat DPO data (~50K entries)
- Additional 4K pairs specifically targeting long-form writing
- For each writing instruction: sample 4 outputs from LongWriter-9B, score with length-following metric (Eq. 1), select highest as positive and randomly choose one of remaining as negative
- Combine with length-following score as in Eq. 1
- 250 steps training
- DPO improves both S_l (+4%) and S_q (+3%) consistently across all length ranges

## LongBench-Write Benchmark

### Structure
- 120 prompts total: 60 Chinese, 60 English
- All include **explicit word count requirements**
- Four length buckets: [0,500), [500,2K), [2K,4K), [4K,20K)
- Seven output types: Literature/Creative Writing (31), Academic/Monograph (22), Popular Science (18), Functional Writing (17), News Report (13), Community Forum (10), Education/Training (9)

### Evaluation Metrics
Two scores, combined:

**S_l (Length Score):**
```
If output length l' > required length l:
  S_l = 100 * max(0, 1 - (l'/l - 1)/3)
If l' <= l:
  S_l = 100 * max(0, 1 - (l/l' - 1)/2)
```
- Perfect score at exact match
- Asymmetric: too-short is penalized more harshly (decays to 0 at 1/3 of required) than too-long (decays to 0 at 4x required)
- Rationale: too-short outputs are "more problematic" than too-long

**S_q (Quality Score):**
GPT-4o as judge, scoring 1-5 on six dimensions:
1. Relevance
2. Accuracy
3. Coherence
4. Clarity
5. Breadth and Depth
6. Reading Experience

Quality evaluation prompt explicitly instructs judge to NOT consider length. S_q = average of six dimension scores.

**Overall: S = mean(S_l, S_q)**

### LongWrite-Ruler Test
8 seed prompts (4 English, 4 Chinese) x 6 length values (1K, 2K, 5K, 10K, 20K, 30K) = 48 prompts
Used to measure maximum achievable output length. Models set temperature=0.5, max_output_length to API maximum.

## Key Results

### Baseline Models (on LongBench-Write)
| Model | Overall S | S_l | S_q | [4K,20K) S_l |
|---|---|---|---|---|
| Claude 3.5 Sonnet | 80.7 | 73.7 | 87.7 | 26.0 |
| GPT-4o | 78.6 | 65.3 | 91.8 | 5.6 |
| GPT-4 Turbo | 67.3 | 47.9 | 86.6 | 0 |
| Llama-3.1-8B-Instruct | 60.3 | 50.0 | 70.6 | 0 |

### LongWriter Models
| Model | Overall S | S_l | S_q | [4K,20K) S_l |
|---|---|---|---|---|
| LongWriter-9B | 80.5 | 78.6 | 82.3 | 80.3 |
| LongWriter-9B-DPO | **84.0** | **82.6** | 85.4 | **90.3** |
| LongWriter-8B | 79.8 | 77.4 | 82.2 | 77.9 |

- LongWriter-9B-DPO ties with GPT-4o in human pairwise evaluation (50/50 win rate)
- LongWriter-9B-DPO wins 58% against LongWriter-9B in human eval
- Maximum generation lengths: 10K-20K words (still limited by <100 training samples above 20K)

### Coherence Verification
Cumulative NLL loss of long-context LLMs (GLM-4-9B, Llama-3.1-8B) on LongWriter outputs decreases at later positions, indicating genuine long-range dependencies rather than concatenated unrelated segments.

## Ablation Findings

1. **LongWriter-6k is critical**: Without it, model can't exceed 2K words; with it, S_l improves and quality S_q improves +5%, mainly in "Breadth and Depth" (+18%)
2. **Plan-augmented data helps S_l but hurts S_q**: Concatenating the writing plan before the content slightly improves length following but decreases quality, because the model learns to output planning text rather than directly generating the writing
3. **Backtranslation data hurts**: Using instruction backtranslation (generating instructions from long outputs in the wild) produces low-quality source texts from web pages (formatting issues, messy content) and instructions that don't align with real user needs

## What Breaks at Longer Lengths

1. **2K wall**: All models without long-output SFT data hit ~2K word ceiling due to training data distribution
2. **Repetition**: AgentWrite outputs occasionally repeat/summarize content from previous paragraphs
3. **Coherence/Clarity trade-off**: AgentWrite's decomposition slightly reduces coherence (-2%) and clarity while improving breadth (+5%)
4. **20K ceiling for trained models**: Even LongWriter models plateau at 10-20K because <100 training examples exceed 20K
5. **Refusal cascading**: At very long required lengths (>10K), proprietary models increasingly refuse, causing average output to *decrease* as required length increases beyond 10K
6. **Parallel generation fails**: Generating paragraphs independently (without previous context) severely hurts coherence (-6%)

## Directly Applicable to Metanovel

1. **AgentWrite as baseline pipeline**: Plan-then-serial-write is immediately usable for chapter-level generation. Each "paragraph" in their system maps to a scene/section in ours.
2. **Length scaling insight**: If we fine-tune models, we MUST include long-output examples. The model literally cannot generate longer than it has seen.
3. **Serial > Parallel**: When generating sections, each must see all prior sections. No shortcuts.
4. **DPO for length compliance**: Their DPO recipe (sample N, score by length adherence, pick best/worst pair) is a direct template for aligning models to follow length specifications in chapter plans.
5. **Quality evaluation dimensions**: The six-dimension rubric (Relevance, Accuracy, Coherence, Clarity, Breadth/Depth, Reading Experience) is usable for our evaluation pipeline, with the explicit instruction to judge quality independent of length.
6. **Asymmetric length penalty**: Their S_l formula penalizing too-short more than too-long matches intuition for story generation (under-length chapters are worse than slightly verbose ones).

## Collection Cross-References

### Already in Collection
- [[Wang_2024_Weaver]] — cited directly; Weaver addresses writing quality through domain-specific training while LongWriter addresses output length scaling
- [[Qian_2023_ChatDev]] — cited as example of multi-agent decomposition approach; LongWriter's AgentWrite pipeline is a simpler plan-then-serial-write variant

### New Leads (Not Yet in Collection)
- Chen et al. (2023b) — LongLoRA: efficient fine-tuning of long-context LLMs — complementary context extension method
- Yuan et al. (2024) — "Following length constraints in instructions" — directly relevant to controlling generation length

### Cited By (in Collection)
- [[Wu_2025_LongEval]] — cites LongWriter as key baseline for long-form generation evaluation

### Conceptual Links (not citation-based)
- [[Wan_2025_CogWriter]] — both address generating 10K+ word texts; CogWriter uses cognitive writing theory with multi-agent planning/reviewing while LongWriter uses SFT data scaling and AgentWrite decomposition — complementary approaches to the same problem
- [[Huang_2024_Ex3]] — Ex3's depth-first tree expansion for long novel generation addresses the same length ceiling problem through architectural decomposition rather than training data scaling
- [[Wang_2024_TempLora]] — Temp-Lora's inference-time training on previously generated text is an orthogonal solution to LongWriter's training-time approach for maintaining coherence at long lengths
- [[Zhou_2023_RecurrentGPT]] — RecurrentGPT's recurrent natural-language memory approach enables arbitrarily long generation without the SFT data length ceiling LongWriter identifies, providing an alternative architectural solution
