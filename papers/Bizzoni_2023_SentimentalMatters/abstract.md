# Abstract

## Original Text (Verbatim)

The task of predicting reader appreciation or literary quality has been the object of several studies. It remains, however, a challenging problem in quantitative literary analyses and computational linguistics alike, as its definition can vary a lot depending on the genre of literary texts considered, the features adopted, and the annotation system employed. This paper attempts to evaluate the impact on reader appreciation, defined as online users' ratings, of sentiment range and sentiment arc patterns versus traditional stylometric features. We run our experiments on a corpus of English-language literary fiction, showing that stylometric features alone are helpful in modelling literary quality, but can be outperformed by analysing the novels' sentimental profile.

---

## Our Interpretation

The paper asks whether the *dynamics* of a novel's emotional trajectory (not just its shape, but its fractal complexity and predictability) can predict how readers will rate it, beyond what surface-level stylistic features capture. Their key finding is that the Hurst exponent -- measuring how persistent or coherent a sentiment arc is over time -- is the strongest single sentiment predictor of quality among novels rated above 2.5, suggesting that well-regarded fiction maintains emotionally coherent but dynamically complex trajectories. This directly extends Reagan et al.'s arc shape work into a quality-of-execution dimension that can be computed automatically on any text.
