# STORYWARS: A Dataset and Instruction Tuning Baselines for Collaborative Story Understanding and Generation

**Authors:** Yulun Du, Lydia Chilton
**Year:** 2023
**Venue:** ACL 2023
**DOI/URL:** https://arxiv.org/abs/2305.08152

## One-Sentence Summary
Provides a 40,135-story collaborative storytelling dataset from 9,494 authors with 12 task types (7 understanding, 5 generation) and an instruction-tuned T5 model (INSTRUCTSTORY) that achieves state-of-the-art performance across fully-supervised, few-shot, and zero-shot scenarios.

## Problem Addressed
Existing story datasets (ROCStories, WritingPrompts, Storium) lack key features needed for collaborative story research: they don't simultaneously provide genre labels, human ratings, open-domain content, multi-turn collaborative authorship, and user-generated content. StoryWars fills this gap with a dataset that has all six properties, enabling research into understanding and generating multi-author collaborative stories.

## Key Contributions
- A novel collaborative story dataset of 40,135 stories from 9,494 authors scraped from storywars.net, with genre labels, human ratings (likes/stars), multi-author turn-taking chapters, and quality filtering via GPT-2 perplexity and content moderation
- A taxonomy of 12 task types (7 understanding + 5 generation) translated into 101 diverse tasks, spanning genre classification, authorship attribution/verification, connectivity inference, temporal inference, story scoring, story segmentation, next chapter generation, conditional story generation, chapter infilling, global infilling, and temporal ordering
- INSTRUCTSTORY, a two-stage instruction-tuned T5-large-lm-adapt (770M) model that uses multitask pre-finetuning followed by single-task finetuning, achieving best overall performance (69.93) across all learning scenarios
- Demonstration that instruction tuning with both understanding and generation tasks (IS) is more effective than instruction tuning with only understanding (IS_U) or only generation (IS_G) tasks

## Methodology

### Dataset Construction
1. Scraped 76k stories from storywars.net (collaborative storytelling platform where users pitch ideas and others contribute chapters)
2. Filtered for English using FastText language identification
3. Removed noisy stories based on GPT-2 perplexity
4. Removed stories shorter than 30 words and chapters shorter than 10 words
5. Removed stories with very low human ratings (likes and stars)
6. Applied OpenAI Content Moderation API and Detoxify toxicity classifier
7. Replaced URLs, email addresses, phone numbers with special tokens
8. Final dataset: 40,135 stories by 9,494 authors

### Story Structure
Each story has:
- Title, likes count, stars count, genre(s)
- Multiple chapters, each by a different author
- Each chapter ends with a "floor" -- highlighted text serving as a prompt for the next author to continue collaboratively
- Each story assumed to have a single dominant genre (long tail of genres simplified)
- Seven key elements extracted: title, genre, floor, chapter content, author, likes, stars

### Task Design
**Understanding tasks (7 types, 96 tasks):**
- Genre Classification (27 fully-supervised, 10 few-shot, 23 zero-shot tasks)
- Author Attribution (30 tasks, 10 authors)
- Author Verification (1 task)
- Connectivity Inference (1 task)
- Temporal Inference (1 task)
- Story Scoring (2 tasks: likes and stars prediction)
- Story Segmentation (1 task)

**Generation tasks (5 types, 5 tasks):**
- Next Chapter Generation: given story_{0:i}, generate chapter_i
- Conditional Story Generation: given story_{0:i}, generate story_{i:}
- Chapter Infilling: given chapter_a and chapter_b, generate chapter between them
- Global Infilling: given previous and next chapters context, fill in a chapter
- Temporal Ordering: given story_permute, rewrite in correct temporal order

### INSTRUCTSTORY Framework
Two-stage training:
1. **Instruction Tuning** (Stage 1): Multitask pre-finetuning on all tasks using instructions instead of task prefixes, training for 5 epochs on the fully-supervised task mix
2. **Single-task Finetuning** (Stage 2): Continual single-task finetuning for each fully-supervised task for 10 epochs

Base model: T5-large-lm-adapt (770M parameters)

## Key Equations

No novel equations. The paper uses standard metrics:
- F-1 score for classification tasks (genre, authorship, verification, temporal/connectivity inference)
- Spearman correlation for story scoring (regression)
- Boundary Similarity for story segmentation
- BERTScore for generation tasks

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Base model | - | - | T5-large-lm-adapt | - | 770M parameters |
| Batch size | - | - | 64 | - | - |
| Learning rate | - | - | 5e-5 | - | Adam optimizer |
| Training steps (instruction tuning) | - | - | 50,000 | - | 5 epochs |
| Warmup steps | - | - | 2,000 | - | - |
| Single-task finetuning epochs | - | - | 10 | - | Per task |
| Max input sequence length | - | tokens | 1,024 | - | Truncated if longer |
| Max target sequence length | - | tokens | 1,024 | - | Truncated if longer |
| Dataset size | - | stories | 40,135 | - | After filtering from 76k |
| Number of authors | - | - | 9,494 | - | - |
| Average words per story | - | words | 367 | - | - |
| Number of task types | - | - | 12 | - | 7 understanding + 5 generation |
| Total tasks | - | - | 101 | - | 96 understanding + 5 generation |
| Genre classification tasks | - | - | 60 | - | 27 full + 10 few-shot + 23 zero-shot |
| Author attribution tasks | - | - | 30 | - | 10 authors x 3 scenarios |

## Implementation Details

### Data Structures
- Stories structured as: {title, genre(s), chapters: [{author, content, floor}], likes, stars}
- Tasks represented as instruction-input-output tuples
- All tasks formatted as text-to-text via natural language instructions (Table 7 in appendix)

### Task Formatting (Table 7)
- Genre classification: `{story} Is this a {genre} story?` -> `Yes or No`
- Authorship attribution: `{story} Is this story written by {author}?` -> `Yes or No`
- Author verification: `Chapter A: {chapter_a} Chapter B: {chapter_b} Are the two story chapters above written by the same author?` -> `Yes or No`
- Connectivity inference: `Chapter A: {chapter_a} Chapter B: {chapter_b} Can Chapter B be the next chapter of Chapter A?` -> `Yes or No`
- Temporal inference: `Chapter A: {chapter_a} Chapter B: {chapter_b} Does Chapter A happen before Chapter B?` -> `Yes or No`
- Story scoring: `{story} How do you like the story above? Please rate the story from 0 to 10:` -> `0.0 - 10.0`
- Story segmentation: `{story} Please segment the story into chapters:` -> `{c_1} ||| {c_2} ||| {c_3} ...`
- Next chapter generation: `{story_{0:i}} Please write a next chapter for the above story:` -> `{chapter_i}`
- Conditional story generation: `{story_{0:i}} Please finish the whole story:` -> `{story_{i:}}`
- Chapter infilling: `Chapter A: {chapter_a} Chapter B: {chapter_b} Please write a chapter between Chapter A and Chapter B:` -> `{chapter_i}`
- Global infilling: `Previous chapters: {story_prev} Next chapters: {story_next} Based on the context of previous and next chapters, please fill in a chapter in between:` -> `{chapter_i}`
- Temporal ordering: `{story_permute} Please rewrite the story in correct temporal order:` -> `{story_correct}`

### Training Details
- Instruction tuning uses instructions instead of Muppet-style task prefixes
- Examples randomly sampled from all tasks at each gradient step
- Best checkpoint selected on dev set performance
- Fully-supervised, few-shot, and zero-shot splits are disjoint to prevent data leakage
- For few-shot: finetune all models with early stopping on dev set
- For zero-shot: compare only INSTRUCTSTORY with T5 and FLAN-T5

### Baselines
- Understanding: BERT-large (345M), RoBERTa-Large (354M), DeBERTa-v2-xlarge (900M)
- Generation: GPT2-medium (345M), GPT2-large (774M), OPT-350m
- Overall: T5-large-lm-adapt (770M) baseline
- Few-shot/zero-shot: FLAN-T5-large (Chung et al., 2022)

## Figures of Interest
- **Fig 1 (page 1):** Example collaborative story from StoryWars with 12 turns, showing "floor" mechanism where highlighted text serves as continuation prompt for next author
- **Fig 2 (page 6):** INSTRUCTSTORY two-stage training diagram showing instruction tuning (stage 1) then single-task finetuning (stage 2) with example task inputs/outputs
- **Table 1 (page 3):** Dataset comparison showing StoryWars uniquely has all six properties (genres, human ratings, open-domain, multi-turn, collaborative, user-generated)
- **Table 2 (page 5):** Task statistics with train/dev/test splits for all 12 task types
- **Table 3 (page 7):** Full supervised results showing INSTRUCTSTORY achieves 69.93 overall vs 68.40 for T5
- **Table 4 (page 8):** Few-shot results showing INSTRUCTSTORY at 61.44 vs FLAN-T5 at 59.45
- **Table 5 (page 8):** Zero-shot results showing INSTRUCTSTORY at 60.00 vs FLAN-T5 at 47.79
- **Table 6 (page 8):** Ablation showing IS > IS_U > IS_G > T5 across all scenarios

## Results Summary

### Fully-Supervised (Table 3)
- INSTRUCTSTORY overall: 69.93 (vs T5: 68.40, next best understanding baseline DeBERTa varies by task)
- Understanding AVG: 59.62 (vs T5: 57.56)
- Generation AVG: 84.35 (vs T5: 83.58, vs OPT-350m: 85.00)
- INSTRUCTSTORY outperforms T5 in 24/27 genre classification tasks and 23/30 authorship attribution tasks

### Few-Shot (Table 4)
- INSTRUCTSTORY: 61.44 (vs FLAN-T5: 59.45, vs T5: 43.84)
- Significant improvement over all baselines

### Zero-Shot (Table 5)
- INSTRUCTSTORY: 60.00 (vs FLAN-T5: 47.79, vs T5: 32.09)
- 28.08 point increase over T5, 12.21 point increase over FLAN-T5

### Ablation (Table 6)
- IS (both understanding + generation): best across all scenarios
- IS > IS_U > IS_G > T5 (instruction tuning with both task types outperforms either alone)
- This holds for fully-supervised (61.88 > 61.27 > 60.45 > 60.15), few-shot (61.44 > 59.83 > 54.95 > 54.59), and zero-shot (60.00 > 58.41 > 32.31 > 32.09)

## Limitations
- Single-task finetuning for each downstream task results in multiple models, increasing computational costs
- Model may suffer from catastrophic forgetting when finetuned on new tasks
- Approach of single-task finetuning doesn't preserve multitasking generalization
- Existing automatic evaluation metrics (including BERTScore) may not be comprehensive enough for evaluating creative collaborative story output
- The simplifying assumption of single dominant genre per story loses multi-genre nuance
- Collaborative stories from a single platform may not generalize to all collaborative writing

## Testable Properties
- IS (both task types) should always outperform IS_U and IS_G variants on overall score
- Instruction tuning should improve zero-shot performance more than few-shot or fully-supervised performance (relative to baseline)
- Genre classification performance should vary significantly by genre (e.g., "poetry" consistently high across models, "drama" consistently lower)
- Generation task BERTScores should generally be higher than understanding task F-1 scores
- The "floor" mechanism in collaborative stories should produce more coherent chapter transitions than stories without explicit continuation prompts

## Relevance to Project
The StoryWars dataset is directly relevant to multi-agent story generation systems because it captures real-world collaborative story creation by multiple human authors -- precisely the scenario that multi-agent systems attempt to automate. The dataset's key features include: (1) the "floor" mechanism where each author leaves explicit continuation prompts for the next author, analogous to inter-agent communication protocols in multi-agent systems; (2) genre and quality metadata for evaluating generation; (3) multi-turn structure where different authors maintain coherence across chapters. The 12 task types, especially connectivity inference, temporal inference, chapter infilling, and conditional story generation, provide directly applicable evaluation tasks for assessing whether a multi-agent story generation system can maintain narrative coherence across author/agent transitions. The dataset is publicly available at https://github.com/ylndu/storywars.

## Open Questions
- [ ] How well does the "floor" continuation mechanism translate to multi-agent communication protocols?
- [ ] Could the connectivity inference and temporal inference tasks be used as inline consistency checkers during multi-agent story generation?
- [ ] How does performance scale with longer stories (the average is only 367 words)?
- [ ] Would instruction tuning on StoryWars tasks transfer to evaluating/generating non-collaborative stories?

## Related Work Worth Reading
- Akoury et al. (2020) - STORIUM dataset for machine-in-the-loop story generation (collaborative with game mechanics)
- Rashkin et al. (2020) - PlotMachines: outline-conditioned generation with dynamic plot tracking
- Goldfarb-Tarrant et al. (2020) - Content planning for neural story generation with aristotelian rescoring
- Chhun et al. (2022) - HANNA benchmark for human evaluation criteria of story generation
- Chung et al. (2022) - FLAN-T5 instruction tuning methodology

## Collection Cross-References

### Already in Collection
- **Chhun_2022_HANNA** - cited for evaluation metrics guidance; used to justify BERTScore selection for generation tasks
- **Guan_2022_LOT** - cited as comparable benchmark but limited to Chinese and fewer task types

### New Leads (Not Yet in Collection)
- Akoury et al. (2020) - STORIUM: a dataset with game-based collaborative story mechanics, relevant for comparing collaborative writing paradigms
- Sun et al. (2022) - ChapterBreak: challenge dataset for long-range language models, relevant for chapter-level coherence evaluation
- Coates (1997) - Construction of collaborative floor in women's talk, foundational work on the "floor" concept used in StoryWars

### Supersedes or Recontextualizes
- None. This paper occupies a unique niche as a collaborative multi-author story dataset; does not directly supersede or contradict existing papers in the collection.
