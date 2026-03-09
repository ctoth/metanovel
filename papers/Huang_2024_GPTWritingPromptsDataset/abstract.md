# Abstract

## Original Text (Verbatim)

The improved generative capabilities of large language models have made them a powerful tool for creative writing and storytelling. It is therefore important to quantitatively understand the nature of generated stories, and how they differ from human storytelling. We create the GPT-WritingPrompts dataset, which pairs short stories written by Reddit users in response to 97,219 prompts with comparable generations from GPT-3.5. We quantify the emotional and descriptive features of storytelling for both generative processes, human and machine, along a set of six dimensions. We find that generated stories differ significantly from human stories along all six dimensions, and that human and machine generations display similar biases when grouped according to the narrative point-of-view and gender of the main protagonist. We make our dataset and code publicly available.

---

## Our Interpretation

This paper addresses the question of how LLM-generated short stories systematically differ from human-written ones in terms of character portrayal, using a large-scale paired dataset where the same prompts receive both human and GPT-3.5 responses. The key finding is that GPT stories portray protagonists as more positive, less active, and more dominant than human stories, with less diversity in portrayal, while both humans and machines reproduce the same gender stereotypes in how they depict male vs. female characters. For story generation, this provides both a concrete evaluation framework for measuring character portrayal quality and a warning about the biases that LLM-based writing systems will reproduce unless actively mitigated.
