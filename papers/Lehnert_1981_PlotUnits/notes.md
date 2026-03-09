# Implementation Notes: Plot Units and Narrative Summarization (Lehnert 1981)

## Core Contribution

A formal representation system for narrative plot structure based on three primitive **affect states** connected by four **causal link types**, producing composable **plot units** that encode the emotional/intentional dynamics of stories. These plot units form a graph whose structural properties (connectivity, clustering, pivotal units) directly predict summary quality and narrative cohesion.

## The Representation System

### Three Affect States

Every narrative event is classified from each character's perspective as one of:

| Symbol | State | Meaning |
|--------|-------|---------|
| **+** | Positive Event | Events that please the character |
| **-** | Negative Event | Events that displease the character |
| **M** | Mental State | Goals, desires, plans (affectively neutral) |

Events involving multiple characters require separate affect states per character. E.g., "John marries Mary" = positive for John, positive for Mary, but Mary's father who disapproves = negative.

### Four Causal Link Types

Links are **directed arcs** between pairs of affect states:

| Link | Symbol | Direction | Semantics |
|------|--------|-----------|-----------|
| **Motivation** | m | - -> M or event -> M | Negative event or mental state causes a goal/desire |
| **Actualization** | a | M -> + or M -> event | Mental state leads to a positive event (intention fulfilled) |
| **Termination** | t | event -> event (backward) | A subsequent event surplants/displaces the emotional impact of a prior event |
| **Equivalence** | e | state <-> state (backward) | Two affect states at different times are the same perspective on the same situation |

**Syntactic constraints** (15 of 36 possible pairwise combos are legal):
- m-links must point TO a mental state
- a-links must point FROM a mental state to an event
- t-links and e-links must point: (a) M->M, or (b) event->event

### 15 Primitive Plot Units (Two-State Configurations)

These are the building blocks. Each is a pair of affect states joined by one causal link:

| Name | Pattern | Example |
|------|---------|---------|
| **Motivation** | M )m M | Need advice, so decide to ask a friend |
| **Change of Mind** | M )m M | Want to buy a car, then decide against it |
| **Perseverance** | M )t M | Want to get married (again) after rejection |
| **Enablement** | M )e M | Receive a book and decide to read it |
| **Problem** | + )m M | Get fired and need a job |
| **Success** | M )a + | Ask for a raise and get it |
| **Failure** | M )a - | Proposal of marriage declined |
| **Loss** | M )a + (then t) | Big tax refund turns out to be a mistake |
| **Resolution** | - )t + | Broken radio starts working again |
| **Hidden Blessing** | + )e - (then + )e) | Get audited and they owe you |
| **Mixed Blessing** | - )a M (then +) | Buy a car, it turns out to be a lemon |
| **Neg. Trade-off** | - )t + | Get fired, don't have to take lousy assignment |
| **Pos. Trade-off** | + )t - | Buy new Toyota, then inherit a Porsche |
| **Complex Pos. Event** | + )e - | A gift indicates close friendship |
| **Complex Neg. Event** | - )e + | Lose $100 when wallet is stolen |

### Complex Plot Units (Multi-State Compositions)

Complex units are built by combining primitives. Key named configurations:

**Single-character complex units:**
- **Intentional Problem Resolution** = problem + success + resolution (-M+)a(+)t
- **Fortuitous Problem Resolution** = problem + resolution (no success/actualization)
- **Success Born of Adversity** = problem + success (-M+)a
- **Fleeting Success** = success + loss
- **Starting Over** = success + loss + problem + perseverance
- **Giving Up** = failure + problem + change of mind

**Cross-character complex units (involving 2+ characters):**

Cross-character links use diagonal segments between affect states of different characters. Nine cross-character configurations:

| Name | Pattern | Meaning |
|------|---------|---------|
| **Request** | M \ M | One character's mental state causes another's goal |
| **Enablement** | + \ M | A positive event for one enables a goal for another |
| **Motivation** | - \ M | A negative event for one motivates a goal for another |
| **Threat** | M \ - | Mental state leads to negative event for another |
| **Promise** | M \ + | Mental state leads to positive event for another |
| **Shared Events** | +\+ or -\- | Same event affects both characters similarly |
| **Mixed Events** | +\- or -\+ | Same event affects characters oppositely |

**Major multi-character plot units:**
- **Honored Request** = request + shared success
- **Denied Request** = request + failure for requester
- **Bungled Request** = request + attempt + failure
- **Effective Coercion** = threat + compliance + success
- **Double-Cross** = promise + deceptive agreement + betrayal
- **Competition** = shared mental states + mixed event (one wins, one loses)
- **Retaliation** = negative mixed event -> motivation -> negative mixed event (symmetry)
- **Obligation** = honored request reciprocated
- **Exchange** = serial or simultaneous reciprocal services

## Narrative Cohesion

### Connectivity as Cohesion Metric

The paper defines a formal graph-theoretic framework for measuring narrative cohesion:

**Key definitions:**
- **Related**: Two plot units share a common affect state
- **Connected**: Two plot units A and B where A=B, A is related to B, or there exists a chain of related units connecting them
- **Family F(A)**: Set of all plot units related to A
- **Cluster K**: Set of all plot units connected to each other
- **Maximal Family**: Largest family in a cluster
- **Pivotal Unit**: The plot unit whose family is the maximal family
- **Top-level Unit**: A plot unit not entailed by any other unit in the cluster
- **Size o(K)**: Number of top-level units in cluster K
- **Depth**: max distance from pivotal unit to any unit in cluster
- **Span**: max distance between any two units in cluster

**Strong cohesion** = total connectivity across all plot units (single cluster)
**Weak cohesion** = symmetry in cross-character affect links (same pattern mirrored)
**No cohesion** = disconnected plot units with no affect-level connection

### Cohesion and Summarization Quality

The paper demonstrates with the "COMSYS story" (competition/retaliation narrative) that:
- Summaries covering more plot units are judged as better (6-8 units = good, 3 units = poor)
- Plot units can be present explicitly, implicitly (via inference), or by implication (IMP)
- Some plot units are "pivotal" in driving inferences about other units (retaliation drives competition inference)

## Summary Generation Algorithm

### Five-Step Process for Simple Clusters

1. **Find all top-level plot units** in the cluster K
2. **Derive the plot unit graph structure** (connectivity)
3. **Identify the pivotal unit** P (unit with maximal family)
4. **Generate a base-line summary** S from a generational frame for P
5. **Augment S** with information from plot units related to P

### Generational Frames

Every plot unit has associated natural language templates:
- Competition: "X and Y both [M], but Y [+]"
- Retaliation: "Because Y's [?] caused a [-] for X, X (later) [+]ed to cause a [-] for Y"

Knowledge-specific frames override general frames when domain concepts (like "promotion") are detected via parallel mental states.

### Integration Methods

Two techniques for augmenting base-line summaries with related plot unit information:
1. **New clause addition**: Add an entirely new clause to the summary
2. **Reference refinement**: Further specify existing references in the base-line summary

Example progression:
- Base: "Because John prevented Bill from getting a job at IBM, Bill later prevented John from getting a job."
- +competition: "Because John was promoted over Bill at IBM, Bill later prevented John from getting a job."
- +success born of failure: "Because John was promoted over Bill at IBM, Bill started his own company, and later prevented John from getting a job."
- +denied request: "Because John was promoted over Bill at IBM, Bill started his own company, and later refused to give John a job when he asked for one."

## Applicability to Story Generation (Metanovel)

### As a Planning Representation

Plot units provide a **character-centric, affect-driven intermediate representation** for narrative planning:
- Define the emotional trajectory per character as a sequence of affect states
- Specify causal links between states to ensure narrative logic
- Compose primitive units into complex patterns to build full plot arcs
- The named configurations (competition, retaliation, double-cross, sacrifice, etc.) serve as **reusable narrative micro-patterns**

### As a Consistency Checker

The connectivity/cohesion framework can be used to:
- **Detect disconnected subplots**: If the plot unit graph has multiple clusters, the story may lack cohesion
- **Identify missing causal links**: Unlinked affect states suggest narrative gaps
- **Measure narrative complexity**: Cluster depth, span, and number of top-level units quantify structural complexity
- **Verify symmetry**: Cross-character affect symmetry (strong/weak cohesion) can be verified automatically

### As an Evaluation Metric

- Stories with higher connectivity across plot units should produce better summaries
- The number of top-level units in the plot graph predicts narrative complexity
- Plot unit coverage in generated text can be measured (are all planned units present explicitly or by inference?)

### Relationship to Other Papers in Collection

- **FACTTRACK (Lyu 2024)**: Pre-facts/post-facts decomposition is conceptually similar to affect state transitions, but FACTTRACK operates on propositional facts rather than emotional valence
- **SCORE (Yi 2025)**: Item state tracking parallels affect state tracking but at object level rather than character-emotional level
- **DOME (Wang 2024)**: Temporal knowledge graphs serve a similar structural role to plot unit graphs but without the affect-state typing
- **Reagan 2016 Emotional Arcs**: The six emotional arc shapes are macro-level patterns; plot units provide the micro-level building blocks that compose into those arcs
- **Generative Agents (Park 2023)**: The memory stream's importance/recency/relevance scoring could be enhanced with affect state annotations to better capture plot-relevant memories

## Key Limitation

Plot unit analysis is only applicable to narratives containing character plans, goals, and themes. Purely descriptive or perceptual text (sunsets, burnt steaks, waking up) cannot be analyzed with this framework. The paper notes this is not a practical limitation since people cannot comfortably summarize such texts either.

## Collection Cross-References

### Already in Collection
- [[Meehan_1977_TALESPIN]] — cited; Meehan's metanovel/TALE-SPIN is the story generation system Lehnert references, both from Yale's AI lab
- [[Reagan_2016_EmotionalArcsStories]] — plot units provide micro-level affect-state building blocks that compose into Reagan's six macro-level emotional arc shapes
- [[Lyu_2024_FACTTRACK]] — pre-facts/post-facts decomposition parallels affect state transitions but operates on propositional facts rather than emotional valence
- [[Yi_2025_SCORE]] — item state tracking parallels affect state tracking at object level rather than character-emotional level
- [[Wang_2024_DOME]] — temporal knowledge graphs serve similar structural role to plot unit graphs without affect-state typing
- [[Park_2023_GenerativeAgents]] — memory stream could be enhanced with affect state annotations

### New Leads (Not Yet in Collection)
- Schank and Abelson (1977) — *Scripts, Plans, Goals, and Understanding* — foundational goal-based narrative understanding
- Rumelhart (1975) — "Notes on a Schema for Stories" — the EPISODE schema approach that plot units improve upon

### Cited By (in Collection)
- [[Damiano_2022_NarrativeStructureSurvey]] — surveys plot units as narrative representation
- [[Piper_2023_ComputationalNarrativeUnderstanding]] — references Lehnert's plot unit formalism
- [[Young_2013_PlansNarrativeGeneration]] — references in context of narrative planning representations

### Conceptual Links (not citation-based)
- [[Bizzoni_2023_SentimentalMatters]] — Bizzoni's computational sentiment analysis of fiction operates at the same valence-tracking level as plot units but uses continuous sentiment scores rather than discrete affect states — could provide the empirical grounding for plot unit transitions
- [[Tian_2024_LLMHumanLevelNarratives]] — Tian's analysis of LLM narrative arcs (turning points, arousal/valence dynamics) maps directly onto plot unit affect state transitions — plot units provide the formal mechanism for the narrative structure deficiencies Tian documents
- [[Zhang_2024_MLD-EA]] — MLD-EA's action-emotion extraction pipeline for detecting narrative gaps is functionally a modern NLP implementation of plot unit analysis
