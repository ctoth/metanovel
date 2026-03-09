# Implementation Notes: Co-Writing Screenplays and Theatre Scripts with Language Models

## What This Paper Is
An evaluation of **Dramatron**, a hierarchical prompt-chaining system for co-writing scripts/screenplays, by 15 theatre and film industry professionals (playwrights, screenwriters, directors, actors, producers) in 2-hour co-writing sessions with open-ended interviews. Five scripts were also staged at the Edmonton International Fringe Theatre Festival. This is the largest expert user study on co-creative authorship with LLMs to date.

## The Dramatron System (Hierarchical Story Generation)

### Architecture: Prompt Chaining Hierarchy
1. **Log line** (human provides) -> single sentence describing central dramatic conflict
2. **Title** (LLM generates from log line)
3. **Characters** (LLM generates character descriptions from log line)
4. **Plot outline** (LLM generates sequence of scene summaries from log line + characters) -- each scene = location + narrative arc position + beat
5. **Location descriptions** (LLM generates for each unique location)
6. **Scene dialogue** (LLM generates from beat + location + characters + log line)

Each layer's output becomes context for the next layer's prompt. This is the core hierarchical generation pattern.

### Key Design Choices
- **Model**: Chinchilla 70B (DeepMind), trained on 1.4T tokens of MassiveText
- **Prompts**: Few-shot (1-4 examples), two prompt sets tested (Ancient Greek tragedy "Medea" and sci-fi)
- **Sampling**: Nucleus sampling, top-p=0.9, temperature=1.0, max 511 tokens per generation
- **Loop detection**: Cuts generated text into blocks (delimited by 2 blank lines), counts repetitions, re-samples with new seed if block repeats 3+ times
- **Narrative structure**: Uses Freytag's pyramid (Exposition, Inciting Incident, Rising Action, Conflicts/Complications/Dilemmas, Climax, Falling Action, Resolution, Denouement) -- each scene tagged with its position in arc

### Interactive Co-Writing Workflow
At each hierarchy level, writers can:
- **Regenerate**: Run LLM again with same prompt (new random seed)
- **Continue**: Extend from end of previous generation (flat generation)
- **Edit**: Manually modify any output text
- Navigate forward and backward in hierarchy (edit log line -> regenerate plot -> etc.)

Three modes identified by participant p1:
1. Interactive co-authorship (generate/edit at each level)
2. Modifying output from one full automated generation
3. Cherry-picking from 3-4 parallel generations

## What Industry Professionals Think

### Strongly Positive (Survey: N=13 respondents)
- **Surprised by AI outputs**: 92% agreed (46% strongly)
- **Enjoyed writing with AI**: 77% agreed (69% strongly)
- **Scripts felt unique**: 69% agreed (46% strongly)
- **Felt collaborative**: 77% agreed (54% strongly)
- **Found AI helpful**: 84% agreed (38% strongly)
- **Able to express creative goals**: 77% agreed (23% strongly)

### Mixed/Negative
- **Ease of use**: Only 61% agreed (split responses)
- **Pride in output**: Only 46% agreed
- **Ownership**: More than half felt they did NOT own the co-written script

### Key Finding: Film/TV professionals liked it more than theatre professionals
- Film/TV background: highest scores on surprise, enjoyment, collaboration, helpful, expression, ease, ownership
- Theatre background: highest on enjoyment, collaboration, helpful, creative expression -- but lowest on expression, ease, pride, and ownership
- Reinforces structural criticism: log line conditioning suits screenwriting more than playwriting

## Professional Evaluation Criteria (What They Look For)

### What Professionals Praised
1. **Hierarchical structure**: Nearly all (13/15) enthusiastic about being able to see narrative arc, work at different levels
2. **Inspiration/unblocking**: All participants found it useful for getting unstuck
3. **World building**: Model generates characters, relationships, locations writers hadn't considered
4. **Content generation speed**: "AI can come up with 5 scripts in 5 minutes"
5. **Stageability after editing**: Several said co-written scripts could be staged after human editing

### What Professionals Found Lacking

#### 1. Lack of consistency and long-term coherence
- Dialogue not character-based or consistent
- Logic gaps between scenes
- Characters not consistent within themselves
- "I want the characters to be more consistent within themselves" (p12)
- "There is a bit of confusion in the logic, gaps in logic" (p11)

#### 2. Lack of common sense and embodiment
- "Things that it is hard to show on stage -- such as a cat"
- No awareness of what is stageable vs. not stageable
- Input space constrained when interfacing with storytelling AI

#### 3. Lack of nuance and subtext (CRITICAL)
- "Show, not tell" principle violated -- too much information explicitly stated
- "Playwriting is about realistic dialogue... all of the things around subtext"
- "AI will never write Casablanca, or A Wonderful Life. It might be able to write genre boxed storytelling"
- Log line element became central in generation, making text overly on-the-nose
- Dialogue too literal -- "does what it says on the tin"

#### 4. Lack of character motivation
- "The stories do not finish. The character journeys are not complete"
- "Where is the emotional motivation, stuff that might exist in the backstory?"
- Characters lack wants, needs, drives
- "A character comes into play and says right what they want" -- no subtlety
- "The conflict should be something inside the character"

#### 5. Stereotypes and bias
- Gender bias: protagonists both male, supporting characters all female
- Female characters defined by relationships to others
- Ageism in outputs
- Cultural appropriation risk with character names
- Too literal and predictable -- "relationships so tight and prescriptive"

#### 6. Generation loops / repetition
- All participants noticed repetitive dialogue loops
- Some found positive aspects ("repetition leaves room for subtext")
- Others would cut the loops

### Structural Problems Identified

#### Log line conditioning problem
- Hard for writers to come up with a good log line that conditions everything
- "Packing the action into the log line: this is a panic moment for the writer"
- Log line is not a closed synopsis -- "less descriptive and more prescriptive"
- Some writers want to start with character/obstacle, not log line

#### Parallel dialogue generation problem
- Each scene's dialogue generated independently (parallel)
- No awareness of previous scene's dialogue
- "From the scene beats, it has no idea of what the previous dialogue contained"
- "If it didn't read its last scene, how can you get the last scene into the next generation?"
- Sequential dialogue generation with previous scene context would significantly improve quality

#### Top-down hierarchy criticism
- Playwrights argued against strictly top-down: "Why generate characters first? In the way [we] work, [we] often come with characters at the end"
- Log line could be post-hoc -- "often times playwrights find out what the play is about after [they] finish it"
- Need for back-and-forth between hierarchy levels, not just top-down

## Quantitative Edit Analysis
- Plot outline was LEAST edited part of the script
- Participants tended to DELETE longer location descriptions and dialogue loops
- Participants tended to REWRITE character descriptions
- 4 participants added to outputs; 8 tended to remove/curate from outputs
- When choosing from multiple generations, writers did NOT pick most lexically similar to log line (Jaccard similarity not predictive, p=0.926)
- No significant difference in repetition scores between chosen and unchosen outputs

## Staging Results (Edmonton Fringe Festival)
- 5 scripts co-written with Dramatron were staged, 7 performances over 2 weeks
- Cast of 4-6 improvisers per show; first half was the script, second half improvised
- Two professional reviews: both positive
- Reviewer 1: "proves that artificial intelligence can in fact write a hit Fringe play"
- Reviewer 2: noted "a certain flatness in the dialogue, which runs to declarations" -- but this served the improvisation format well
- Post-show discussions echoed interview themes: glitch style, repetitiveness, agency attribution

## Suggested Improvements from Professionals
1. **Character relationship modeling**: "Can we make the system relationship-driven?" -- social graph of characters
2. **Narrative arc within scenes**: Fitting beginning/middle/end within each scene, not just across the whole play
3. **Querying the world**: "Have you engaged [the AI] by trying to give it notes?" -- ability to ask questions about the world
4. **Iterative rewriting**: "Can we ask the system to re-write with a style or context?"
5. **Stella Adler's Ws**: "The model needs to know the Ws (Who? What? Where? Why? How?)"
6. **Non-Western narrative structures**: "There has been a push away from systems of Western dramaturgy" -- don't limit to Freytag's pyramid

## Ethical Issues Raised by Participants
1. **Bias and offensive language** in generated output
2. **Automation cannibalizing creative work**: "It would free the artist from writing formulaic scripts, [but] it also replaces work opportunities"
3. **Copyright/plagiarism**: concern about training data sources; distinction between verbatim, paraphrase, and idea plagiarism
4. **Authorship**: "Who is the author?" -- fundamental question about co-created text
5. **Cultural appropriation**: AI generating text from perspectives of identities not its own

## Key Takeaways for Story Generation Systems

### What Works
- Hierarchical generation produces far better coherence than flat generation
- Writers strongly prefer being able to intervene at every level
- Multiple generation candidates (cherry-picking) is highly valued
- The system excels at generating "provocations" and source material, not finished work
- Formulaic/genre content (TV, film) better suited than literary theatre

### What Doesn't Work
- Parallel scene generation without cross-scene context
- Strictly top-down hierarchy (need back-and-forth)
- Log line as sole seed (too constraining for some writers)
- No character motivation/internal state modeling
- No subtext capability -- everything stated explicitly
- No embodiment awareness (what's physically possible)

### Design Implications
1. **Sequential scene generation** with previous scene context is critical
2. **Character relationship graphs** should drive generation, not just log lines
3. **Subtext and show-don't-tell** are the hardest unsolved problems for LLM creative writing
4. **Edit-based workflow** (AI generates, human curates) is the natural interaction pattern
5. **Ownership decreases** when AI generates content -- design for human-primary workflows
6. **Multiple candidates** at every generation step enables creative choice
7. **Non-linear hierarchy** -- writers need to go back and forth between levels, not just top-down

## Collection Cross-References

### Already in Collection
- [[Chen_2024_HoLLMwood]] — HoLLMwood's Writer/Editor/Actor multi-agent screenplay framework addresses several of Dramatron's limitations (iterative feedback, role-playing for character enrichment)
- [[Han_2024_IBSEN]] — IBSEN's director-actor framework with character memory systems addresses the character relationship modeling that professionals requested
- [[Li_2024_AIWritingAssistance]] — empirically validates Mirowski's observation about ownership decreasing when AI generates content

### New Leads (Not Yet in Collection)
- Yuan et al. (2022) — Wordcraft: Google AI co-writing system — related human-AI collaborative writing
- Lee et al. (2022) — CoAuthor: human-AI collaborative writing dataset — collaborative writing dataset

### Cited By (in Collection)
- [[Ahuja_2025_FlawedFictions]] — cites Dramatron as prior work
- [[Atmakuru_2024_CS4]] — references in story generation context
- [[Chen_2024_HoLLMwood]] — references as baseline/prior work
- [[Chen_2025_HAMLET]] — references hierarchical generation approach
- [[Han_2024_IBSEN]] — references as prior work in AI drama
- [[Huot_2025_AgentsRoomNarrativeGeneration]] — cites as hierarchical generation baseline
- [[Lee_2024_WritingPath]] — references outline-guided generation approach
- [[Lin_2025_R2NovelScreenplay]] — references as screenplay generation work
- [[Ma_2024_MoPS]] — references hierarchical generation
- [[Pei_2024_SWAG]] — cites in story generation context
- [[Wang_2023_EIPEText]] — references hierarchical approach
- [[Wang_2024_ASPStoryGeneration]] — cites as prior work
- [[Wang_2024_StoryVerse]] — references for interactive narrative
- [[Wu_2025_ImmersionAgencyInteractiveDrama]] — cites for interactive drama
- [[Yang_2024_StoryEvaluationSurvey]] — surveys as story generation system
- [[Zhu_2023_E2EStoryPlotGenerator]] — references hierarchical pipeline

### Conceptual Links (not citation-based)
- [[Paton_2008_DraftingDevelopingFiction]] — Paton's empirical finding that professional writers iterate non-linearly between planning/drafting/revision directly validates the professional critique of Dramatron's strictly top-down hierarchy
- [[Wilson_2023_FictionWriterPlotOutlining]] — Wilson's plotter/pantser spectrum and the finding that even plotters revise iteratively confirms the professional feedback that Dramatron needs back-and-forth between outline levels
- [[Wang_2024_Weaver]] — WawaWriter's human-AI collaborative writing platform addresses many of Dramatron's identified gaps (multi-agent co-editing, RAG integration)
- [[Chakrabarty_2023_FalsePromiseCreativity]] — the "flatness in dialogue" and "everything stated explicitly" criticisms of Dramatron align with Chakrabarty's documented LLM failure modes (flat metaphors, over-explained emotions, lack of subtext)
