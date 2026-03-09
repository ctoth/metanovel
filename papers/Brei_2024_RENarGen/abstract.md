# Abstract

## Original Text (Verbatim)

Human writers often bookend their writing with ending sentences that relate back to the beginning sentences in order to compose a satisfying narrative that "closes the loop." Motivated by this observation, we propose RENarGen, a controllable story-generation paradigm that generates narratives by ensuring the first and last sentences are related and then infilling the middle sentences. Our contributions include an initial exploration of how various methods of bookending from Narratology affect language modeling for stories. Automatic and human evaluations indicate RENarGen produces better stories with more narrative closure than current autoregressive models.

---

## Our Interpretation

This paper tackles the problem of narrative closure -- the feeling that a story has come full circle and "closed the loop" satisfactorily. The key finding is that explicitly generating related start and end sentences before filling in the middle produces stories that humans consistently prefer over standard left-to-right generation, across both fine-tuned small models and prompted large language models. For story generation systems, this provides a concrete, implementable mechanism for improving reader satisfaction: generate the endpoints first to establish closure, then fill in the narrative middle, rather than hoping autoregressive generation will naturally produce a satisfying ending.
