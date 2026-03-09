# Abstract

## Original Text (Verbatim)

We present Creative Help, an application that helps writers by generating suggestions for the next sentence in a story as it being written. Users can modify or delete suggestions according to their own vision of the unfolding narrative. The application tracks users' changes to suggestions in order to measure their perceived helpfulness to the story, with fewer edits indicating more helpful suggestions. We demonstrate how the edit distance between a suggestion and its resulting modification can be used to comparatively evaluate different models for generating suggestions. We describe a generation model that uses case-based reasoning to find relevant suggestions from a large corpus of stories. The application shows that this model generates suggestions that are more helpful than randomly selected suggestions at a level of marginal statistical significance. By giving users control over the generated content, Creative Help provides a new opportunity in open-domain interactive storytelling.

---

## Our Interpretation

Creative Help addresses the gap between fully autonomous story generators and constrained interactive fiction by providing an assistive writing tool that suggests next sentences while keeping the human writer in control. The key methodological contribution is using normalized Levenshtein edit distance between AI suggestions and user modifications as an objective, built-in evaluation metric -- a precursor to the edit-based evaluation paradigm later seen in Akoury et al.'s STORIUM USER metric. While the tf-idf retrieval approach over blog stories has been superseded by neural methods, the human-AI collaborative writing paradigm and the edit-as-quality-signal concept remain relevant to designing interactive story generation systems.
