# Abstract

## Original Text (Verbatim)

We introduce CLAUSE-ATLAS, a resource of XIX and XX century English novels annotated automatically. This corpus, which contains 41,715 labeled clauses, allows to study stories as sequences of eventive, subjective and contextual information. We use it to investigate if recent large language models, in particular gpt-3.5-turbo with 16k tokens of context, constitute promising tools to annotate large amounts of data for literary studies (we show that this is the case). Moreover, by analyzing the annotations so collected, we find that our clause-based approach to literature captures structural patterns within books, as well as qualitative differences between them.

---

## Our Interpretation

The paper addresses the bottleneck of manually annotating entire novels for computational literary analysis by testing whether GPT-3.5-turbo can reliably label every clause in a book as describing an event, a subjective experience, or contextual information. The key finding is that the LLM's annotation quality matches human-level agreement, and that analyzing the resulting label sequences reveals meaningful structural patterns (genre signatures, narrative pacing, transition dynamics) that would be invisible at coarser annotation granularities. For story generation, this provides a clause-level diagnostic framework for evaluating whether generated narratives have appropriate balances and transitions between action, introspection, and world-building.
