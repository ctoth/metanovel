# Abstract

## Original Text (Verbatim)

Personalization is critical for improving user experience in interactive writing and educational applications, yet remains understudied in story generation. We study the task of personalizing story generation, where our goal is to mimic an author's writing style, given other stories written by them. We collect *Mythos*, a dataset of 3.6k stories from 112 authors, with an average of 16 stories per author, across five distinct sources reflecting diverse story-writing settings. We propose a two-stage pipeline for personalized story generation: first, we infer authors' implicit writing characteristics and organize them into an *Author Writing Sheet*, which is validated by humans to be of high quality; second, we simulate the author's persona using tailored persona descriptions and personalized story rules. We find that stories personalized using the Author Writing Sheet outperform a non-personalized baseline, achieving a 78% win-rate in capturing authors' past style and 59% in similarity to ground-truth author stories. Human evaluation supports these findings and further highlights trends, such as Reddit stories being easier to personalize, and the Creativity and Language Use aspects of stories being easier to personalize than the Plot.

---

## Our Interpretation

This paper tackles the problem of making LLM-generated stories sound like they were written by a specific author, rather than producing generic output. The key innovation is the "Author Writing Sheet" -- a structured profile of an author's style organized as claim-evidence pairs across four narrative dimensions -- which is incrementally built from the author's past stories and then used to guide personalized generation. For story generation systems, this provides a practical, cost-efficient method for capturing and reproducing individual writing voices, with the finding that stylistic elements (creativity, language use) are more transferable than structural elements (plot, character development) being particularly informative for system design.
