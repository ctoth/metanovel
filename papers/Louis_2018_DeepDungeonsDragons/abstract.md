# Abstract

## Original Text (Verbatim)

An essential aspect to understanding narratives is to grasp the interaction between characters in a story and the actions they take. We examine whether computational models can capture this interaction, when both character attributes and actions are expressed as complex natural language descriptions. We propose role-playing games as a testbed for this problem, and introduce a large corpus of game transcripts collected from online discussion forums. Using neural language models which combine character and action descriptions from these stories, we show that we can learn the latent ties. Action sequences are better predicted when the character performing the action is also taken into account, and vice versa for character attributes.

---

## Our Interpretation

The paper asks whether knowing who a character is (their physical traits, personality, abilities) helps predict what they do in a story, and vice versa. Using RPG forum transcripts where character sheets and action posts are naturally separated, they show that LSTM language models with character context produce lower perplexity on action text, confirming the bidirectional link between character identity and narrative behavior. This is an early empirical validation of the principle that character-conditioned generation should produce more coherent fiction, directly relevant to how multi-agent story systems should feed character state into text generation.
