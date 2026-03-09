# Abstract

## Original Text (Verbatim)

Vladimir Propp's "Morphology of the Folk Tale" presented a meticulous analysis of a basic type of story into several layers of constituents that could be recombined to make new stories. Early adaptations of a very limited portion of this account to generate stories were criticized on the grounds that the representation was too simple. The present paper considers how the more complex aspects of Propp's analysis might be implemented computationally. The original descriptive representation of stories is augmented with solutions inspired by reverse engineering some of the more complex examples of tales analyzed by Propp in his book. The revised computational model includes important aspects of narrative such as the distinction between fabula and discourse, the use of embedded stories and constructs of narrative structures with more than one plot line.

---

## Our Interpretation

The paper addresses a longstanding gap in computational narratology: Propp's morphology has been used computationally only in its simplest form (a single sequence of character functions), but the original analysis describes much richer structures including multi-move tales with shared characters, cross-move dependencies, and fabula-to-discourse reordering. Gervas reverse-engineers the complex examples from Propp's own book to build a more complete computational model. For story generation systems, the key takeaway is the role combo data structure (making character-role assignments explicit per plot event) and the dependency tracking mechanism that constrains how parallel plot threads can be interleaved -- both are architectural patterns applicable well beyond folk tales. The lack of quantitative evaluation and the restriction to template-based generation mean the system itself is not directly usable, but the structural patterns it formalizes are valuable design inputs for any multi-plot, multi-character narrative planning system.
