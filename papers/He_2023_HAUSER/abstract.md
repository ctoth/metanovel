# Abstract

## Original Text (Verbatim)

Similes play an imperative role in creative writing such as story and dialogue generation. Proper evaluation metrics are like a beacon guiding the research of simile generation (SG). However, it remains under-explored as to what criteria should be considered, how to quantify each criterion into metrics, and whether the metrics are effective for comprehensive, efficient, and reliable SG evaluation. To address the issues, we establish HAUSER, a holistic and automatic evaluation system for the SG task, which consists of five criteria from three perspectives and automatic metrics for each criterion. Through extensive experiments, we verify that our metrics are significantly more correlated with human ratings from each perspective compared with prior automatic metrics. Resources of HAUSER are publicly available at https://github.com/Abbey4799/HAUSER.

---

## Our Interpretation

The paper addresses the problem that existing automatic evaluation metrics (like BLEU and BERTScore) are poor at judging simile quality because they compare surface text rather than the meaningful components of a simile (what is being compared to what, and how). HAUSER solves this by decomposing simile evaluation into five criteria across three independent perspectives -- quality (relevance + logical consistency + sentiment consistency), creativity (vehicle novelty), and informativeness (vehicle richness) -- and shows these component-aware metrics correlate much better with human judgment than any prior automatic metric. For story generation, this establishes that evaluating figurative language requires domain-specific, component-level metrics rather than generic text overlap measures, a principle applicable to assessing any structured creative writing element.
