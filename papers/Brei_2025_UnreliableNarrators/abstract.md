# Abstract

## Original Text (Verbatim)

Often when we interact with a first-person account of events, we consider whether or not the narrator, the primary speaker of the text, is reliable. In this paper, we propose using computational methods to identify unreliable narrators, i.e. those who unintentionally misrepresent information. Borrowing literary theory from narratology to define different types of unreliable narrators based on a variety of textual phenomena, we present TUNa, a human-annotated dataset of narratives from multiple domains, including blog posts, subreddit posts, hotel reviews, and works of literature. We define classification tasks for intra-narrational, inter-narrational, and inter-textual unreliabilities and analyze the performance of popular open-weight and proprietary LLMs for each. We propose learning from literature to perform unreliable narrator classification on real-world text data. To this end, we experiment with few-shot, fine-tuning, and curriculum learning settings. Our results show that this task is very challenging, and there is potential for using LLMs to identify unreliable narrators. We release our expert-annotated dataset and code at https://github.com/adbrei/unreliable-narrators and invite future research in this area.

---

## Our Interpretation

This paper formalizes the literary concept of "unreliable narration" into three computational classification tasks of increasing difficulty, creating the first dataset and benchmark for detecting when a first-person narrator is untrustworthy. The key finding is that even frontier LLMs struggle significantly with this task (best F1 under 60% for the easiest subtask), confirming that understanding narrator reliability requires deep pragmatic reasoning beyond surface-level text comprehension. For the metanovel project, this provides both a generation vocabulary (the verbal tic and character trope taxonomies for crafting unreliable narrators) and an evaluation framework (detecting whether generated narrators exhibit intended or unintended unreliability patterns).
