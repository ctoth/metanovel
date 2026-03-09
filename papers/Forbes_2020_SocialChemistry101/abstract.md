# Abstract

## Original Text (Verbatim)

Social norms -- the unspoken commonsense rules about acceptable social behavior -- are crucial in understanding the underlying causes and intents of people's actions in narratives. For example, underlying an action such as "wanting to call cops on my neighbor" are social norms that inform our conduct, such as "It is expected that you report crimes."

We present SOCIAL CHEMISTRY, a new conceptual formalism to study people's everyday social norms and moral judgments over a rich spectrum of real life situations described in natural language. We introduce SOCIAL-CHEM-101, a large-scale corpus that catalogs 292k rules-of-thumb such as "It is rude to run a blender at 5am" as the basic conceptual units. Each rule-of-thumb is further broken down into 12 different dimensions of people's judgments, including social judgments of good and bad, moral foundations, expected cultural pressure, and assumed legality, which together amount to over 4.5 million annotations of categorical labels and free-text descriptions.

Comprehensive empirical results based on state-of-the-art neural models demonstrate that computational modeling of social norms is a promising research direction. Our model framework, NEURAL NORM TRANSFORMER, learns and generalizes SOCIAL-CHEM-101 to successfully reason about previously unseen situations, generating relevant (and potentially novel) attribute-aware social rules-of-thumb.

---

## Our Interpretation

This paper creates the first large-scale structured resource for computational reasoning about social norms and moral judgments, organizing implicit behavioral rules into a 12-attribute formalism grounded in moral psychology (Moral Foundation Theory). For story generation, the key contribution is the RoT formalism that connects character actions to their underlying social/moral motivations -- enabling systems to reason about why characters act as they do, where interpersonal conflicts arise from norm disagreements, and what cultural/moral expectations constrain character behavior in narratives.
