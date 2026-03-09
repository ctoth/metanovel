# Abstract

## Original Text (Verbatim)

Researchers have argued that large language models (LLMs) exhibit high-quality writing capabilities from blogs to stories. However, evaluating objectively the creativity of a piece of writing is challenging. We use the Torrance Tests of Creative Thinking (TTCT), which measures creativity as a process, as the Consensual Assessment Technique (CAT) and propose Torrance Test of Creative Writing (TTCW) to evaluate objectively the creativity of a piece of writing. However, evaluating objectively the creativity of a piece of writing is challenging. We use the Torrance Test of Creative Thinking (TTCT), which measures creativity as a product, specifically around the four dimensions of Fluency, Flexibility, Originality and Elaboration. We implement a human assessment of 48 stories written either by professional authors or by LLMs, and implement a human assessment of 48 stories written either by professional authors or by LLMs using TTCW. Our analysis shows that LLM-generated stories pass 3-10X less TTCW tests than stories written by professionals. In addition, we find that no popular large language models (LLMs) is capable of generating creative text that can fool human experts into believing it is of professional quality, despite passing a set of 14 creativity tests to individual tests followed by natural language rationales justifying their answers.

---

## Our Interpretation

This paper tackles the fundamental question of whether LLMs can truly write creatively, not just fluently. By adapting the established Torrance creativity framework into 14 binary tests covering fluency, flexibility, originality, and elaboration, the authors create a reproducible expert evaluation protocol and demonstrate a massive creativity gap: professional New Yorker stories pass ~12/14 tests while the best LLMs (Claude, GPT-4) pass only ~4/14. For story generation systems, this means that creativity -- not coherence or fluency -- is the primary deficit to address, and that LLMs cannot reliably evaluate their own creative output.
