# Abstract

## Original Text (Verbatim)

We introduce Dramatis, a computational model of suspense based on a reformulation of a psychological definition of the suspense phenomenon. In this reformulation, suspense is correlated with the audience's ability to generate a plan for the protagonist to avoid an impending negative outcome. Dramatis measures the suspense level by generating such a plan and determining its perceived likelihood of success. We report on three evaluations of Dramatis, including a comparison of Dramatis output to the suspense reported by human readers, as well as ablative tests of Dramatis components. In these studies, we found that Dramatis output corresponded to the suspense ratings given by human readers for stories in three separate domains.

---

## Our Interpretation

Dramatis operationalizes the intuition that suspense is about how hard it seems for the hero to escape danger: it converts this into a planning problem where plan cost (driven by a memory-based salience model) equals suspense level. The key contribution is making this tractable by searching for one best escape plan rather than enumerating all paths, validated against human ratings on three film-derived story pairs. For the metanovel project, this provides a formal metric for evaluating and targeting suspense in generated story outlines, potentially approximable via LLM prompting without requiring STRIPS formalism.