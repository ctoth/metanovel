# Abstract

## Original Text (Verbatim)

Planning-based narrative generation is effective at producing stories with a logically-sound flow of events, but it can be limiting due to the rigidity of its constraints and the high burden on the domain author to define story-world objects, initial states, and author and character goals. Giving the system the freedom to add objects and events to the story-world history arbitrarily can improve variety and reduce authorial burden, but risks leading to stories that seem jarringly contrived to the audience. I propose to use question-answering as the antidote to contrivance in a highly-generative interactive narrative system: By modeling the player's beliefs about the story world, inferring the implicit questions the player may be asking through their interactions, and answering those questions in a way consistent with the player's prior knowledge, a system could focus on creating cohesion in the ways that matter most to the player while accepting a degree of contrivance in the details that the player is likely to overlook.

---

## Our Interpretation

The paper addresses the tension between logical rigor and creative flexibility in narrative generation: planning-based systems produce coherent stories but are rigid and labor-intensive, while relaxing constraints risks contrivance. The proposed solution is to model what the audience is actually wondering about and focus coherence effort there, accepting that not every story detail needs rigorous justification. This "contrivance budget" concept — allocating consistency effort based on reader salience rather than uniformly — is relevant to any long-form story generation system that must balance quality with computational cost.
