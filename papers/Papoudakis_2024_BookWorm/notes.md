# BookWorm: A Dataset for Character Description and Analysis

**Authors:** Argyrios Papoudakis, Mirella Lapata, Frank Keller
**Year:** 2024
**Venue:** EMNLP 2024 Findings
**DOI/URL:** https://arxiv.org/abs/2410.10372

## One-Sentence Summary
This paper introduces BookWorm, a dataset pairing full-length Gutenberg Project books with human-written character descriptions (brief factual profiles) and character analyses (in-depth interpretive essays), and benchmarks retrieval-based vs. hierarchical long-context approaches for generating these from book-length inputs.

## Problem Addressed
Prior work on character understanding either focused on short stories, used book summaries instead of full texts, or treated characters as isolated entities. No existing dataset paired complete novels with both factual character descriptions and deeper interpretive character analyses, making it impossible to benchmark models on true book-length character comprehension.

## Key Contributions
- **BookWorm dataset**: 324 unique books with 5,869 character descriptions (avg. 88 words) and 133 books with 1,328 character analyses (avg. 602 words), sourced from Gutenberg Project texts paired with human-authored descriptions/analyses from SparkNotes, GradeSaver, Cliffnotes, and Shmoop
- **Two tasks**: (1) character description -- generating brief factual profiles, and (2) character analysis -- generating in-depth interpretations including personality, development, and social context
- **Joint character description**: a variant where the model must describe all characters in a story sequentially, testing whether knowing all characters helps or hurts
- **Comprehensive benchmarking** of extractive heuristics, zero-shot LLMs, and fine-tuned models with different retrieval strategies (BM25, coreference-based) and hierarchical processing
- **Finding**: retrieval-based approaches consistently outperform hierarchical methods; fine-tuned Llama-3 with coreference-based retrieval achieves best factual accuracy
- **Fact-based evaluation taxonomy**: six categories for classifying character facts -- Role, Relationship, Personality, Event, Mental State, Other Fact

## Methodology

### Dataset Construction
1. **Source texts**: Public domain books from Gutenberg Project, archived via Web Archive
2. **Source annotations**: Human-written character descriptions and analyses from four literature websites (SparkNotes, GradeSaver, Cliffnotes, Shmoop)
3. **Matching**: Book titles matched between Gutenberg and literature websites (after removing punctuation, lowercasing), then manually verified
4. **Filtering**: Books from "philosophy" genre excluded; descriptions < 30 words and analyses < 200 words filtered out
5. **Split**: 80/10/10 train/validation/test based on book titles (not characters) to avoid data leakage

### Task Formulations
- **Separate character description/analysis**: Given a book and a character name, generate description/analysis for that single character
- **Joint character description**: Given a book and a list of all character names, generate descriptions for every character

### Retrieval Strategies
1. **Lead-k baseline**: Extract first k sentences mentioning the character (k=4 for description, k=25 for analysis)
2. **BM25 retrieval**: Use character name as query, select top 80 paragraphs with highest BM25 score
3. **Coreference-based retrieval**: Use BookNLP library to resolve coreferences, extract paragraphs where target character is mentioned (including pronominal references)

### Hierarchical Processing
- Split book into 8k token chunks
- Generate intermediate description for each chunk
- Concatenate intermediate descriptions
- Feed to model for final merged output

### Models Evaluated
- **Zero-shot**: Llama-3-8B-Instruct (8,192 token context)
- **Fine-tuned**: LongT5-base (16,384 tokens), Llama-3-8B-Instruct (with LoRA, rank 8, alpha 16)
- **Additional**: GPT-4o-mini (128k context) for comparison experiments

### Evaluation Metrics
1. **ROUGE** (R-1, R-2, R-L): Standard text overlap metrics
2. **Entity Mention Recall (EntMent)**: Recall of character entity mentions using named entity recognition (Spacy)
3. **BERTScore (BS)**: Semantic similarity via contextual embeddings (DeBERTa-Xlarge)
4. **Entailment-based metrics**:
   - **NLI (Natural Language Inference)**: Whether generated text is entailed by reference
   - **QA-F1**: Generate questions from output, answer from reference, measure F1
5. **PRISMA**: Fact-based evaluation adapted from VeriScore/FactScore:
   - Extract fine-grained facts from generated text
   - Classify each fact as True/False against reference
   - Categorize facts into: Role, Relationship, Personality, Event, Mental State, Other Fact
   - Compute F1 across categories

## Key Equations

No novel equations. Evaluation metrics are standard (ROUGE, BERTScore, NLI entailment, QA-based F1).

## Parameters

| Name | Symbol | Units | Default | Range | Notes |
|------|--------|-------|---------|-------|-------|
| Lead-k (description) | k | sentences | 4 | - | Based on avg sentences per description |
| Lead-k (analysis) | k | sentences | 25 | - | Based on avg sentences per analysis |
| BM25 top paragraphs | - | paragraphs | 80 | - | Selected by BM25 score with character name as query |
| LongT5 context | - | tokens | 16,384 | - | Encoder-decoder model |
| Llama-3 context | - | tokens | 8,192 | - | Decoder-only model |
| GPT-4o-mini context | - | tokens | 128,000 | - | Closed-source model |
| LoRA rank | r | - | 8 | - | For Llama-3 fine-tuning |
| LoRA alpha | alpha | - | 16 | - | For Llama-3 fine-tuning |
| Learning rate (LongT5) | - | - | 1e-4 | - | Constant |
| Learning rate (Llama-3) | - | - | 2e-5 | - | With linear decay |
| Batch size | - | - | 1 | - | With gradient accumulation step of 4 |
| Training epochs | - | - | 4 | - | Selecting checkpoint with lowest validation loss |
| Decoding temperature | - | - | 0.4 | - | Sample decoding |
| Avg book length | - | words | ~95,000 | - | For both tasks |
| Avg description length | - | words | 88.79 | - | Output |
| Avg analysis length | - | words | 602.65 | - | Output |
| Avg characters per book | - | - | 9.74 (desc) / 5.69 (anal) | - | - |
| Annotator agreement (Fleiss' Kappa) | - | - | 74.64 | - | For fact category classification |
| GPT-4o-mini annotator agreement (Cohen's Kappa) | - | - | 62.47 | - | With human majority vote |

## Implementation Details
- All experiments on single Nvidia A100 or H100 GPU (joint description used two H100s)
- LongT5 fully fine-tuned (~10 GPU hours for description, ~4 for analysis)
- Llama-3 fine-tuned with LoRA via AdamW optimizer (~8 GPU hours for description, ~3 for analysis)
- BookNLP library used for coreference resolution
- ROUGE via google-research implementation; BERTScore via DeBERTa-Xlarge
- Entity mention recall via Spacy NER module
- Dataset released at: https://github.com/apapoudakis/BookWorm

## Figures of Interest
- **Fig 1 (page 1-2):** Example of character description vs. analysis for Esther Summerson from Bleak House -- shows the difference between factual profile and interpretive analysis
- **Fig 2 (page 4):** Distribution of literary genres -- novels dominate, followed by plays, poems, short stories, novellas
- **Table 1 (page 3):** Dataset statistics comparing BookWorm with BookSum and LiSCU
- **Table 2 (page 7):** Main results across all models for both tasks (ROUGE, EntMent, BERTScore)
- **Table 3 (page 7):** QA and entailment evaluation for fine-tuned models
- **Table 4 (page 8):** PRISMA evaluation broken down by fact category (Role, Relationship, Personality, Event, Mental State, Other Fact)
- **Table 5 (page 8):** Separate vs. joint character description results

## Results Summary

### Key Findings
1. **Lead-k performs poorly**: Despite being strong in generic summarization, extracting first-k character mentions fails for character understanding (substantially lower ROUGE than abstractive models)
2. **Retrieval beats hierarchical**: Both BM25 and coreference-based retrieval consistently improve performance; coreference outperforms BM25 for description, BM25 sometimes better for analysis
3. **Llama-3 > LongT5**: Llama-3 consistently outperforms LongT5 across both tasks
4. **Fine-tuned Llama-3 + coref is best**: Achieves highest scores in most metrics (R-1: 30.36, R-L: 19.84, EntMent: 35.78, BS: 57.63 for description; best NLI: 50.85 for analysis)
5. **Facts about events and relationships are hardest**: PRISMA evaluation shows models score highest on Role and Personality facts but struggle with Event and Mental State facts
6. **Joint description is harder than separate**: Models perform consistently worse when describing all characters at once
7. **Character names in prompt help**: Providing a list of character names improves separate description metrics
8. **Data contamination concern**: No-context experiments show pretrained models have memorized some BookWorm texts, with analysis task showing high contamination

### Best Model Performance (Fine-tuned Llama-3 + coref)
- Description: R-1=30.36, R-2=6.75, R-L=19.84, EntMent=35.78, BS=57.63
- Analysis: R-1=33.93, R-2=6.55, R-L=15.67, EntMent=18.28, BS=53.10
- Description NLI: EM=13.29, F1=17.36, NLI=40.21
- Analysis NLI: EM=8.49, F1=11.27, NLI=50.85

## Limitations
- Books are public domain (pre-1927), limiting diversity of literary styles and themes
- Character descriptions/analyses sourced from study guide websites, which may have biases or gaps
- 8,192 token context limit for Llama-3 is far shorter than full books (~95k words)
- Data contamination: pretrained models may have seen BookWorm test books during pretraining
- Evaluation metrics have limitations: QA-based evaluation can be too punitive when there's no lexical overlap; ROUGE doesn't capture semantic quality; NLI metrics are computationally expensive for full-book inputs
- Analysis task has fewer training samples (1,328 vs. 5,869 for description)
- Joint character description was only tested with hierarchical approach in zero-shot (Llama-3-70B)

## Testable Properties
- Retrieval-augmented models should achieve higher entity mention recall than models without retrieval on character-centric generation tasks
- Coreference-based retrieval should capture more character mentions than keyword-based retrieval (BM25) for characters frequently referred to by pronouns
- Character descriptions should be shorter and more factual than character analyses (avg 88 vs 602 words)
- Models should score higher on Role and Personality fact categories than on Event and Mental State categories in PRISMA evaluation
- Joint character description should produce lower per-character quality than separate description
- Providing character name lists in prompts should improve metrics over prompts without character names
- Extractive oracle should achieve highest ROUGE but not necessarily highest semantic/entailment scores

## Relevance to Project
This paper is relevant to story generation systems in several ways:
1. **Character consistency evaluation**: The fact-based evaluation taxonomy (Role, Relationship, Personality, Event, Mental State, Other Fact) provides a structured framework for evaluating whether generated characters are internally consistent
2. **Character understanding as prerequisite**: Understanding characters in existing novels is a precursor to generating characters -- the retrieval strategies and evaluation metrics could be adapted for checking character consistency during generation
3. **Retrieval vs. hierarchical for long texts**: The finding that retrieval-based approaches outperform hierarchical chunking for character-related tasks informs the design of long-form generation systems that need to maintain character coherence
4. **Joint character description difficulty**: The finding that models struggle to describe multiple characters jointly has implications for multi-character story generation -- suggesting that character-by-character processing may be more reliable than holistic approaches
5. **PRISMA evaluation pipeline**: The fact extraction, verification, and categorization pipeline could be adapted as a post-generation character consistency checker

## Open Questions
- [ ] Would larger context windows (e.g., 128k+ tokens) change the retrieval vs. hierarchical trade-off?
- [ ] Can the PRISMA fact categories be extended to cover character arc progression over time?
- [ ] How would retrieval-augmented generation perform on character consistency checking during story generation (not just description)?
- [ ] What is the performance ceiling if data contamination is fully controlled for?
- [ ] Could the coreference-based retrieval approach be inverted for story generation -- using it to ensure all references to a character remain consistent?

## Related Work Worth Reading
- Brahman et al. (2021) -- LiSCU dataset for character descriptions from book summaries
- Kryściński et al. (2021) -- BookSum, literary text summarization dataset
- Chang et al. (2024) -- Hierarchical approach for book summarization (BooookScore)
- Song et al. (2024) -- VeriScore metric for factual verification
- Min et al. (2023) -- FactScore for fine-grained factual evaluation
- Wu et al. (2021) -- Hierarchical book summarization
- Weiland (2016) -- Character arcs in fiction writing

## Collection Cross-References

### Already in Collection
- None of the directly cited papers appear to be in the current collection

### New Leads (Not Yet in Collection)
- Brahman et al. (2021) -- LiSCU dataset with character descriptions paired with book summaries -- relevant for character understanding evaluation
- Chang et al. (2024) -- BooookScore for hierarchical book-length summarization -- relevant for long-form processing strategies
- Song et al. (2024) -- VeriScore metric -- relevant for factual evaluation of generated text
- Min et al. (2023) -- FactScore -- foundational for fine-grained factual accuracy evaluation
- Kryściński et al. (2021) -- BookSum -- large-scale literary summarization dataset

### Supersedes or Recontextualizes
- None -- this paper introduces a new dataset rather than extending an existing one in the collection
