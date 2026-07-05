# What Representations Narrative Theory Requires — and Which Naive LLM Pipelines Lack

**Synthesis report for the metanovel build plan.**
Scope: ~46 narrative-theory and computational-narrative papers under `papers/`. This report answers a single question: *what internal representations does narrative theory say a novel-generation system must maintain, that a "prompt-the-model-chapter-by-chapter" pipeline does not?*

The through-line: **a naive LLM pipeline generates text (discourse) directly from a prompt, collapsing every layer that narrative theory says must be represented and manipulated separately.** Theory does not merely describe finished novels; it specifies *data structures and operations* — a fabula distinct from its telling, a causal graph, per-character knowledge states, a tension curve, a ledger of promises to the reader — that a competent author (human or machine) holds and revises. LLMs hold none of these explicitly; they hold a token context window. Everything below is a representation the theory demands and the context window fails to be.

---

## 1. The story/discourse separation and its data structures

### The distinction (Genette; Chatman 1978; Bal 1985; Barthes 1966)

Every strand of narratology since the 1960s partitions a narrative into layers. The names differ but the cut is the same:

| Layer | Genette | Chatman | Bal | Barthes | What it holds |
|---|---|---|---|---|---|
| Events in causal-chronological order | histoire | story (events + existents) | **fabula** | Functions | what happened, when, to whom, why |
| The arrangement/selection/pacing of the telling | récit | discourse | **story** | (Narration relations) | order, duration, frequency, focalization, emphasis |
| The act/voice of telling | narration | discourse transmission | **text** | Narration | who narrates, to whom, with what reliability/distance |

Bal's three-layer model (fabula / story / text) is the sharpest for engineering because it puts an explicit middle layer between "what happens" and "the words." **The load-bearing claim: the same fabula can be realized as unboundedly many discourses.** A generation system that goes straight from outline to prose (DOC, DOME, most LLM pipelines) has an outline that is a *partial fabula* and prose that is *text*, but no represented **story layer** — no explicit, revisable record of the ordering, focalization, and pacing decisions. Bal's notes make this exact point: current systems "go from outline directly to text, without explicit focalization or pacing decisions."

### Genette's three axes = the concrete parameters of the story layer

Genette decomposes the fabula→discourse transform into three families, and Chatman, Bal, Lönneker (2005), Montfort (2007), and Akimoto (2012) all adopt them. These are the actual knobs:

- **Order** (`tense`): chronological vs. anachrony — **analepsis** (flashback) and **prolepsis** (flash-forward), each with *reach* (how far) and *span* (how much). A represented fabula timeline is the *precondition* for any anachrony; you cannot flash back to an event you never placed on a timeline.
- **Duration** (`speed`): the five pacing modes — **pause** (discourse continues, story-time frozen: description), **stretch** (slow motion), **scene** (real-time, dialogue), **summary** (compression), **ellipsis** (story-time skipped). Montfort implements this as a single `speed` float 0–1 controlling what proportion of events get narrated.
- **Frequency**: **singulative** (tell once what happened once), **repetitive** (tell N times what happened once — Rashomon), **iterative** (tell once what happened N times — "every morning she…").

Plus **mood** (distance; focalization — see §4) and **voice** (narrating time: subsequent/prior/simultaneous; narrative level: extra/intra/metadiegetic; person: hetero/homodiegetic).

### Concrete data structures this implies

1. **A fabula event store**: events as state-transitions with chronological timestamps, agents, locations — independent of narration order. (Bal: "chronological sequence of logically connected events.") Montfort's *IF Actual World* and Akimoto's *story tree* are working implementations; DOME's temporal knowledge graph and FACTTRACK's fact-intervals are the LLM-era partial equivalents.
2. **A story-layer plan / "Plan for Narrating"**: Montfort's PFN is the clearest artifact — a dictionary of per-scene narration parameters (`order`, `speed`, `frequency`, `focalized`, `narrator`, `narratee`, `time`, person flags). This is exactly the missing middle layer; it is a *style sheet for narration* attachable per chapter/scene.
3. **Akimoto's discourse-transform engine**: 13 tree-transformation techniques (analepsis/prolepsis variants, pause, ellipsis, repeating, paralipsis) built from 5 primitives (delete/copy/conjoin/substitute/create), driven by 10 discourse parameters (suspense, hiding, complexity, descriptiveness, temporal-independency, …). Proof that the story→text transform is *formally computable* from a fabula tree — not something that must be left implicit in a prose prompt.
4. **Kernel/satellite (Chatman) = nucleus/catalyser (Barthes) typing on every event.** Kernels are branching points whose removal breaks story logic; satellites are removable elaboration. This is the *importance weight* an outline needs: kernels are what planning must fix and preserve; satellites are what prose generation fills in. Barthes adds two more unit classes — **Index** (points to trait/atmosphere; requires inference) and **Informant** (ready-made fact: names, ages, places) — giving a 4-way tag for any narrative unit.

**What LLM pipelines lack:** any persistent artifact distinguishing fabula-time from telling-order, any per-scene pacing/focalization plan, and any importance typing on events. They generate in chronological order at uniform pace because the representation that would let them do otherwise (a fabula they can reorder, a duration knob they can turn) is never built. Tian (2024) empirically confirms the symptom: LLM stories have compressed turning points and flat pacing — the signature of a missing story layer.

---

## 2. Causal structure: what makes events feel motivated rather than arbitrary

A sequence of events is not a plot. Theory converges — from cognitive psychology, French structuralism, and AI planning independently — on the claim that **motivatedness is a property of a represented graph of relations among events, not of the events themselves.**

### Causal chains (Trabasso & van den Broek 1985)

The single strongest empirical result in the collection. Encode a story as a **causal network**: nodes = events, directed edges = causal necessity, tested counterfactually ("had A not occurred, B would not have"). Two structural measures dominate:
- **Causal-chain membership** — is the event on a path from opening to resolution?
- **Causal connectivity** — how many causal links does it have?

Together these account for **73–87% of variance** in what readers recall and judge important; story-grammar category adds only 1–8% on top. **Implication:** a coherence checker can be built directly — every event should have ≥1 causal antecedent and ≥1 consequent; an unbroken causal chain must run from setup to resolution; dead-end events (connected but not on any path to the resolution) should be minimized or given explicit function. This is a *validation pass over a represented event graph* — impossible without the graph.

### Branching sequences and per-agent valence (Bremond 1966)

Bremond replaces Propp's fixed linear chain with a tree of **elementary sequences**: each is a triad (virtuality → actualization / non-actualization → goal-attained / not-attained), a binary choice at every node. Two representational demands fall out:
- **Every opened process must be resolved or explicitly left open** — a process-level consistency check *above* item-level fact-tracking. (You opened a quest; is it closed or deliberately suspended?)
- **Per-agent perspective**: "each agent is his own hero" — the same event is amelioration for one character, degradation for another. Narrative valence must be tracked *per character*, not globally. This is the theoretical warrant for per-character state (see §4) and for Reagan's emotional arcs (which are Bremond's amelioration/degradation cycles composed).

### Affect graphs (Lehnert 1981, Plot Units)

An orthogonal causal representation, character- and emotion-centric rather than propositional. Each event is an **affect state** per character (+, −, or M = mental/goal) linked by four causal arc types (motivation, actualization, termination, equivalence). These compose into named **plot units** — *success, failure, problem, resolution, retaliation, competition, double-cross, honored/denied request* — a vocabulary of reusable dramatic micro-patterns. Graph connectivity across plot units is a cohesion metric: disconnected clusters = incoherent subplots. This captures what a propositional fact-graph misses: the *emotional logic* of who is helped/hurt and why they act.

### Intentional planning: the plot-vs-character axis (Riedl & Young 2010, IPOCL; Young 2013; Porteous 2009; Meehan 1977)

The planning tradition contributes the sharpest formalization of *motivatedness*. A standard planner finds action sequences that reach a goal but produces unbelievable characters (the princess kills the king "because the plan needed it"). **IPOCL** adds an **intentionality flaw**: every character action must sit inside a **frame of commitment** — the character has a goal G, the action provably advances G, and G is itself motivated (by disposition or a prior event). An action with no such frame is a defect to repair.

- **This is a checkable representation**: for any generated action, can we trace *character → goal → motivating event*? If the chain is broken, the action feels arbitrary. This is the formal core of "why did that character do that?"
- **CPOCL** (Ware, via Young 2013) extends it to **conflict**: represented as *threatened causal links between two characters' frames* plus *non-executed steps* (a character tried and failed). Critically, IPOCL alone *cannot represent failure* — a fatal gap for drama, which CPOCL fixes.
- **Porteous**: author intent as **declarative trajectory constraints** (`sometime`, `sometime-before`, `at-end`) held *separately* from the world model — the theoretical basis for treating author-specified beats as a swappable constraint layer over an otherwise character-driven simulation.
- **Meehan's TALE-SPIN** gives the cautionary catalogue: "mis-spun tales" arise from missing world/knowledge representations — characters act on information they don't possess, fail to "notice" their environment, loop infinitely. Every one is a *representation gap*, not a prose problem.

**What LLM pipelines lack:** an explicit causal/intentional graph. They produce locally plausible sentences whose global causal and motivational structure is unrepresented and therefore unchecked. Ahuja (2025, FlawedFictions) shows frontier models can barely detect planted continuity errors in stories over ~1000 words — precisely because they have no causal graph to check against. The deliberative-vs-simulation spectrum (IPOCL vs. Generative Agents) is a *representational* choice the system must make explicitly.

---

## 3. Dramatic tension as a computable quantity

Theory treats tension/suspense not as an ineffable mood but as a **function computable from represented story state and a represented reader model** — which means it can be a target curve, an evaluation metric, and a steering signal.

Three complementary formalizations:

- **Dramatis (O'Neill & Riedl 2014)**: suspense is **inversely proportional to the feasibility of the protagonist's best escape plan.** Assume the threatened bad outcome; search for the single cheapest plan that averts it; plan cost = suspense. Reader salience is modeled by **MEI-P**, a spreading-activation memory over Zwaan's five situation indexes (time, space, protagonist, causality, intentionality). Suspense curve = plan cost over time; overall suspense = area under the curve. *LLM-tractable approximation:* prompt "how could the protagonist escape here?", rate feasibility, invert.
- **Wilmot & Keller (2020)**: suspense as **uncertainty reduction** over neural story-state representations (forward-looking) beats "surprise" (backward-looking); reaches ρ≈0.69, statistically indistinguishable from the human ceiling. Sentence-level, measurable on generated prose, and its peaks align with turning points. This is the *measurement layer*.
- **Szilas (2013)**: tension arises from **narrative paradox** — two contradictory goals. Actions live in a 2-D "paradox space"; tension rises when the trajectory crosses an axis (switches which goal is favored) and decays otherwise. Endings fall into four quadrants (goal-A × goal-B success/failure). This is the *structural cause* of tension: no contradictory goals ⇒ no tension possible.

Underlying all three is **Gerrig's (1993) problem model** (see §7): suspense = strong reader preference + systematic elimination of the protagonist's escape routes. Reagan's six emotional arcs supply the *macro* target shape; Wilmot/Dramatis supply *local* texture. Mateas's Façade already closed the loop operationally — it scores and sequences story "beats" to track a target Aristotelian tension arc, using `score = 1/e^|slope_target − ΔT_beat|`.

**Required representations:** (a) a **target tension/emotional arc** (Reagan's six shapes as presets); (b) a **reader-salience model** to weight what's currently in play (MEI-P / an attentional model); (c) a **contradictory-goal / open-threat structure** so tension *can* exist; (d) a **measured tension curve** over the draft for closed-loop revision. **LLM pipelines lack all four**, which is why Tian (2024) finds LLM arousal curves flat — there is no represented tension to shape.

---

## 4. Discourse-level machinery: what controllable narration requires

Narration is not "pick 1st or 3rd person." It is a set of independent, per-scene-variable parameters, each demanding its own representation.

### Focalization ≠ voice (Bal 1985; Hicke 2024; Genette)

Bal's central refinement: **who sees (focalizer) is independent of who speaks (narrator).** A third-person narrator can focalize internally through one character (restricted to what she knows). Genette's three modes — **zero** (omniscient), **internal** (bound to a character), **external** (observer, no inner access) — are the settings. This is the mechanism for controlling *information flow to the reader*: suspense needs restricted focalization; dramatic irony needs the reader to know more than the focal character.

- **The required representation is a per-character knowledge/perception state** — Montfort's **Focalizer Worlds** (each character's partial copy of the world, grown by SENSE events; `FW_X ⊆ IFAW`; the omniscient "COSMOS" actor has `FW = IFAW`). Internal focalization is then *enforceable*: the narrator may only reference what is in the focal character's world. Ryan (2025) generalizes this to **private character worlds** (knowledge, wishes, obligations, goals, plans) and argues plot dynamics *are* the effort to align private worlds with the actual world.
- **Hicke (2024)** shows GPT-4o annotates focalization at F1≈85% (human-level), so consistency can be *verified* post-hoc: did the chapter meant to be internally focalized through X actually stay there? Internal focalization also correlates with sensory-language density — a concrete generation cue.

### RST relations and intentional/attentional structure (Mann & Thompson 1988; Grosz & Sidner 1986)

At the level of how spans of text cohere:
- **RST**: 23 rhetorical relations (Elaboration, Evidence, Cause, Concession, Background, Motivation…) organized as **nucleus–satellite** trees, split into *subject-matter* vs. *presentational* (relations that exist to *increase the reader's* desire/belief/regard). The synopsis test — keep nuclei, drop satellites, still coherent — is a coherence checker. Coherence lives in *relational propositions* that have no reliable surface markers, so it cannot be checked by string matching.
- **Grosz & Sidner**: discourse = three interacting structures — **linguistic** (segments), **intentional** (a hierarchy of discourse-segment-purposes linked by *dominance* and *satisfaction-precedence*), and **attentional** (a *stack* of focus spaces tracking what's currently salient). The focus-space stack is a direct model for **context-window / RAG scoping**: what should be "in scope" at each point. The interruption taxonomy (true interruption / flashback / digression) formalizes non-linear narration.

### Discourse modes (Song 2017) and narrative voice/reliability (Booth 1961; Brei 2025; Stone 2023; Lönneker 2005)

- **Song's five discourse modes** — narration, description, exposition, argument, emotion-expressing — map onto the fiction-craft distinctions scene/summary, showing/telling, infodump, theme, interiority. Empirically, *quality correlates with mode variety*; pure narration scores poorly. A mode classifier is a real-time texture check on generated prose.
- **Booth's implied author + narrator** and **five distance axes** (narrator↔implied-author, narrator↔character, narrator↔reader, implied-author↔reader, implied-author↔character). **Unreliability = narrator's norms diverge from the implied author's.** Representing this requires **parallel state**: what the narrator *claims* vs. what is *actually true in the fabula* (Stone's "twice-fictional" layering; Nabokovian trapdoors). Naive generation has one channel and cannot be systematically unreliable.
- **Lönneker's narrative-levels formalism** (Types 0/1/embedded, with `toldBy`/`toldIn` relations) represents frame stories and embedded narrations — who is telling what to whom, recursively.

**What LLM pipelines lack:** per-character knowledge states (so focalization slips and characters "know" what they shouldn't), an attentional/focus model (so context management is ad hoc), rhetorical-relation structure (so coherence is unchecked), a discourse-mode balance signal, and the dual narrator/fabula channel required for controllable reliability. Liu (2026)'s survey confirms the **narration level is the most understudied** in LLM work; focalization and reliability are barely operationalized.

---

## 5. Foreshadowing, payoff, and promises to the reader

This is the representation most specific to *novel-length* work and most conspicuously absent from LLM pipelines, because the relevant spans (setup→payoff) exceed any prompt's effective attention.

### Foreshadow–Trigger–Payoff pool (Yun 2026, CFPG) — flagged highest-priority

CFPG formalizes a narrative promise as an **executable F-T-P triple**: a **Foreshadow** (a setup creating a "causal debt"), a **Trigger** (the condition under which the payoff becomes eligible), and a **Payoff** (the resolving event). The system maintains a **Foreshadow Pool** — a global, persistent state of all unfulfilled commitments — and runs a **Select–Generate–Update loop**: a `codify` gate promotes only triggered foreshadows to "active," generation is conditioned on active payoff constraints, and resolved commitments are retired while new setups are extracted. This explicitly distinguishes the two failure modes — **premature payoff** (spoils suspense) and **missing payoff** (the dangling setup). Empirically: Should-Payoff-Rate >0.96 with the pool vs. ~0.5–0.6 for prompting; **mean setup→payoff distance is 20.9 sentences, max 230** — far beyond reliable in-context tracking, which is exactly why an external ledger is required. Attention analysis shows the pool creates a focused "attention spike" on the setup during payoff generation that baseline prompting lacks.

### Hermeneutic code / distortion (Barthes) and the Chekhov economy (Ryan 2009)

- Barthes: **suspense is "distortion" — the separation of correlated nuclei across the text.** A promise is a nucleus opened; its payoff is that nucleus closed at a distance. Distance = tension.
- **Ryan's cheap-plot-tricks taxonomy** gives the *anti-patterns* a payoff system must avoid or use knowingly: 7 CPTs (extraordinary coincidence, tell-tale letter, false news, calumniator credited, amazing symmetry, **deus ex machina**, interrupted action) plus **plot holes** (characters acting against common sense). Evaluative levers: thematic adequacy, genre expectation, position in arc (resolution-time coincidences are worse than setup-time ones), and **character autonomy** (readers reject "puppets of authorial whimsy"). Ryan's *retrospective construction* model — imagine the climax, build the causal chain backward — matches the backward-planning of HAMLET and Xie (2024).

**Required representation:** a **promise ledger** — a persistent, addressable set of open commitments with trigger conditions and scheduled payoffs, checked every generation step and at the end (nothing left dangling; nothing fired early). This unifies naturally with FACTTRACK-style fact-intervals ("what is true") and SCORE-style item tracking, but tracks a distinct thing: **"what must eventually happen."** No LLM pipeline maintains this; it is the direct cause of the common "introduced a mysterious box, never opened it" failure.

---

## 6. Real writers' processes → configuration dimensions

Two empirical studies of professional practice (Paton 2008, 40 Australian novelists; Wilson 2023, plotter/pantser analysis) show the writing *process* is not a fixed pipeline but a space of choices — which means the system's process should be *configurable*, not hard-coded.

- **Iterative, non-linear phases.** Both find the canonical phases (idea → research → development/planning → drafting → revision) are **cycled, overlapped, and repeated**, not run once in order. A strict linear plan→write→edit pipeline mismodels how novels are actually made. (CogWriter and Re3's plan-draft-rewrite-edit are the computational analogues; Re3 notably found *revision during generation beats post-hoc correction* — matching the edit-as-you-go writers.)
- **Plotter ↔ Pantser is a spectrum, and most professionals sit in the middle.** 40% of Paton's writers use no outline yet all pre-plan (start/end points, character sketches). Wilson: professed plotters improvise and professed pantsers plot when needed; approach varies *by project*. ⇒ **Config dimension 1: planning depth / outline-vs-discovery** (maps to DOC's fixed outline vs. DOME's dynamic outline).
- **Two editing strategies**: *edit-as-you-go* vs. *complete-draft-then-revise*. ⇒ **Config dimension 2: inline vs. post-hoc revision** (maps to inline consistency checking like FACTTRACK/SCORE vs. a revision pass like CritiCS).
- **Creative voice vs. critical voice** (Wilson): free generation and structural critique are distinct modes that *should not operate on the same text simultaneously*. ⇒ justifies separating generation agents from critique/editor agents (HoLLMwood Writer/Editor, Agents' Room). Paton's "field" (editors, critics) = the evaluator/critic agent role; her observation that characters "take over" = the warrant for autonomous character agents (Park 2023).
- **Genre sets planning depth** (Wilson): SF/fantasy front-load world-building; literary fiction reconceptualizes as it goes. ⇒ **Config dimension 3: genre-conditioned planning weight.**
- Structural scaffolds are near-universal regardless of approach: three-act + "Magnificent 7 plot points"; 15 Booker plot types (Damiano/Berhe 2022 traces the Aristotle→Propp→Freytag→Todorov→Hauge genealogy and shows all reduce to beginning-middle-end with act-boundary variants).

**Design consequence:** the metanovel framework should expose planning-depth, revision-timing, and discovery-vs-outline as *tunable parameters*, not bake in one pipeline. This is the most direct "theory → configuration" mapping in the collection.

---

## 7. The reader model: basis for a "reader simulator" component

The deepest gap. Theory says a story is not judged by its text but by *its effect on a reader's mind* — so the author must maintain a **model of the reader's evolving mental state**. LLMs model the *next token*, not the *reader*.

### Transportation and participatory responses (Gerrig 1993)

Gerrig's two metaphors: readers are **transported** into a story world and **perform** it (active inference, not passive reception). The engine of engagement is **participatory responses (p-responses)** — real-time hopes, fears, preferences, expectations about outcomes. Key mechanisms a reader-simulator would track:
- **Suspense = solution-space elimination**: readers build a model of the protagonist's problem, enumerate escapes, and feel suspense as escapes are eliminated (this is exactly what Dramatis computes — §3).
- **Anomalous suspense**: suspense persists on *rereading* with known outcomes — engagement is moment-by-moment, so predictability isn't fatal if local craft is strong.
- **Curiosity (backward-looking) vs. suspense (forward-looking)** — mystery vs. thriller exploit different p-responses.
- **Side-participation**: readers process character dialogue with Gricean maxims, enabling *dramatic irony* — which requires the system to track the *gap* between reader knowledge and character knowledge (again, per-character worlds, §4).

### Fiction as social simulation (Mar & Oatley 2008)

Fiction *is* an **abstraction + simulation of social experience**; the **character is the simulation engine** (theory-of-mind practice). Two design principles: the **abstraction–vivacity paradox** — use *specific, prototypical concrete details* that invoke general categories (not exhaustive detail, not abstraction); and **psychological realism matters more than setting** — even fantasy needs real emotional logic. This grounds *why* character depth is non-negotiable and why "select, don't dump" is correct.

### Possible-worlds semantics: the reader's inference defaults (Lewis 1978; Ryan 2025)

The reader continuously fills gaps by importing defaults. Lewis formalizes **truth in fiction** with two sources — **explicit content** + **background** (facts carried over from the actual world unless contradicted) — via the **principle of minimal departure**. Ryan (2025) turns this into an implementable **layered canon model**, the reader-model's world knowledge:

1. fictionally-actual world (explicit),
2. actual-world defaults,
3. genre/community defaults (override actual-world where they conflict),
4. source-world defaults (for series/adaptation — "closest possible world" inheritance),
5. **private character worlds** (per-character knowledge/goals).

Minimal departure supplies the *permissible-inference set*; the system fills unstated details from the nearest default layer. Crucially, Ryan distinguishes **accidental contradiction** (repair it) from **intentional contradiction** (preserve it) — a continuity checker must not "fix" deliberate experimental inconsistency. Lewis handles genuine contradictions via *indeterminacy* (minimally-revised versions), not by forcing one reading.

**Required representation:** a **reader-state model** tracking, at each point, (a) what the reader knows vs. what characters know (dramatic-irony gap), (b) active p-responses (open hopes/fears = open promises, links to §5), (c) the reader's current uncertainty (Wilmot's measurable quantity), and (d) the layered default stack for gap-filling. Gerrig provides the process, Ryan the world-knowledge structure, Wilmot the measurement.

---

## The required-representations list (with citations)

The following are representations narrative theory requires that a naive prompt-to-prose LLM pipeline does not maintain. Ordered roughly by how load-bearing and how absent-from-current-systems each is.

1. **Fabula event store separate from telling-order** — an explicit causal-chronological event timeline distinct from discourse sequence. *(Genette; Chatman 1978; Bal 1985; Montfort 2007 IFAW; Akimoto 2012 story tree.)* Partial LLM analogues: DOME temporal KG, FACTTRACK intervals. **Absent as a first-class layer in prompt pipelines.**
2. **A story-layer / Plan-for-Narrating** — per-scene order, duration (pause/scene/summary/ellipsis), frequency, focalization, voice parameters. *(Genette; Montfort's PFN; Lönneker 2005; Akimoto's 10 discourse params.)* **Entirely absent** — the single biggest missing layer; LLMs conflate it into the prose prompt.
3. **Causal event graph with counterfactual necessity edges** — every event with ≥1 antecedent and ≥1 consequent; unbroken chain setup→resolution; dead-ends flagged. *(Trabasso & van den Broek 1985; Bremond 1966; Riedl & Young 2010.)* **Absent** → cause of undetected plot holes (Ahuja 2025).
4. **Character intentionality frames** — every action traceable to a motivated goal (frame of commitment); conflict as threatened links + non-executed steps. *(IPOCL Riedl & Young 2010; CPOCL via Young 2013; Meehan 1977.)* **Absent** → unmotivated character behavior.
5. **Per-character knowledge / private-world state** — what each character has perceived, knows, wants, plans; enables focalization enforcement and dramatic irony. *(Bal 1985; Montfort Focalizer Worlds; Ryan 2025; Bremond per-agent valence; TALE-SPIN mis-spun tales.)* **Absent** → characters "know" what they shouldn't; focalization slips.
6. **Affect/valence graph per character** — plot units (+/−/M states, motivation/actualization/termination links) as emotional coherence layer. *(Lehnert 1981.)* **Absent.**
7. **Tension/suspense as a computed curve + target arc + reader-salience model.** *(Dramatis O'Neill & Riedl 2014; Wilmot & Keller 2020; Szilas 2013; Reagan six arcs; Gerrig problem model; Mateas beat-scoring.)* **Absent** → flat arousal (Tian 2024).
8. **Foreshadow–Trigger–Payoff pool (promise ledger)** — persistent open commitments with triggers and scheduled payoffs; detects premature and missing payoffs. *(Yun 2026 CFPG; Barthes distortion; Ryan 2009 economy.)* **Absent** → dangling setups; mean payoff distance (20.9 sentences) exceeds reliable context tracking.
9. **Rhetorical / discourse-relation structure + focus-space stack** — RST nucleus-satellite relations for coherence; Grosz-Sidner intentional (DSP dominance) + attentional (focus stack) structure for scoping. *(Mann & Thompson 1988; Grosz & Sidner 1986.)* **Absent / ad hoc.**
10. **Discourse-mode balance signal** — narration/description/exposition/argument/interiority mix; variety predicts quality. *(Song 2017.)* **Absent.**
11. **Narrator model with reliability + distance + dual channel** — implied-author vs. narrator norms; parallel "claimed vs. true" state for unreliability; narrative-level embedding. *(Booth 1961; Brei 2025; Stone 2023; Lönneker 2005.)* **Absent** → cannot be systematically unreliable.
12. **Kernel/satellite + 4-way unit typing** — importance weight on every event (kernel vs. satellite) and unit class (nucleus/catalyser/index/informant). *(Chatman 1978; Barthes 1966.)* **Absent** → uniform treatment of load-bearing and disposable events.
13. **Layered canon with minimal-departure defaults** — fictionally-actual + actual-world + genre + source-world + private-character layers; accidental-vs-intentional contradiction distinction. *(Lewis 1978; Ryan 2025.)* Partial analogues: SCORE/FACTTRACK track explicit facts only, not the default hierarchy. **Mostly absent.**
14. **Reader-state model / reader simulator** — reader knowledge vs. character knowledge gap, active p-responses, measured uncertainty, transportation depth. *(Gerrig 1993; Mar & Oatley 2008; Wilmot for measurement.)* **Entirely absent** — the deepest gap; LLMs model tokens, not readers.
15. **Process configuration, not a fixed pipeline** — planning-depth (plotter↔pantser), revision-timing (inline↔post-hoc), genre-conditioned planning, creative-vs-critical mode separation. *(Paton 2008; Wilson 2023.)* Current systems hard-code one pipeline.

### The one-sentence diagnosis

A naive LLM pipeline is a **discourse generator with no fabula, no causal/intentional graph, no per-character world, no tension model, no promise ledger, and no reader model** — it produces the *surface* of narrative while representing none of the *structures* that theory says make narrative cohere, feel motivated, build tension, and pay off. The metanovel framework's core value proposition is to make each of these representations explicit, persistent, and revisable — and (per §6) to expose the process that operates on them as configuration rather than a fixed pipeline.

---

*Sources read for this synthesis: Chatman 1978, Bal 1985, Barthes 1966, Booth 1961, Genette (framework), Trabasso & van den Broek 1985, Bremond 1966, Lehnert 1981, Mandler & Johnson 1977, Riedl & Young 2010, Young et al. 2013, Porteous & Cavazza 2009, Meehan 1977, O'Neill & Riedl 2014, Szilas & Richle 2013, Wilmot & Keller 2020, Grosz & Sidner 1986, Mann & Thompson 1988, Hicke et al. 2024, Lönneker 2005, Song et al. 2017, Akimoto & Ogata 2012, Yun et al. 2026, Ryan 2009, Stone 2023, Gerrig 1993, Mar & Oatley 2008, Lewis 1978, Ryan 2025, Liu et al. 2026, Damiano/Berhe et al. 2022, Piper et al. 2021, Montfort 2007, Mateas & Stern 2003, Paton 2008, Wilson 2023. Genette, Callaway 2002, and Berhe/Damiano lack notes.md; Genette's framework was supplied from the discipline and from Chatman/Bal/Lönneker/Montfort/Akimoto operationalizations.*
