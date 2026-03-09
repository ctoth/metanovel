# Abstract

## Original Text (Verbatim)

LLM-based Interactive Drama is a novel AI-based dialogue scenario, where the user (i.e. the player) plays the role of a character in the story, has conversations with characters played by LLM agents, and experiences an unfolding story. This paper begins with understanding interactive drama from two aspects: Immersion--the player's feeling of being present in the story--and Agency--the player's ability to influence the story world. Both are crucial to creating an enjoyable interactive experience, while they have been underexplored in previous work. To enhance these two aspects, we first propose Playwriting-guided Generation, a novel method that helps LLMs craft dramatic stories with substantially improved structures and narrative quality. Additionally, we introduce Plot-based Reflection for LLM agents to refine their reactions to align with the player's intentions. Our evaluation relies on human judgment to assess the gains of our methods in terms of immersion and agency.

---

## Our Interpretation

This paper tackles the problem of making LLM-powered interactive stories feel more engaging (immersion) and responsive to what the player actually wants to do (agency). The key finding is that explicitly prompting LLMs with playwriting techniques (dramatic situations like "Revenge" or "Cinderella" combined with narrative techniques like suspense and twist) dramatically improves story quality, while a periodic "reflection" mechanism that reads the player's behavior and adjusts the plot chain gives players meaningful influence over the narrative. For story generation systems, this provides a practical architecture for combining structured dramatic planning with runtime adaptability to user/reader behavior.
