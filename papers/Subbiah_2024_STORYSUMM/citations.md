# Citations

## Reference List

Josh Achiam, Steven Adler, Sandhini Agarwal, Lama Ahmad, Ilge Akkaya, Florencia Leoni Aleman, Diogo Almeida, Janko Altenschmidt, Sam Altman, Shyamal Anadkat, et al. 2023. Gpt-4 technical report. *arXiv preprint arXiv:2303.08774*.

Yapei Chang, Kyle Lo, Tanya Goyal, and Mohit Iyyer. 2023. Booookscore: A systematic exploration of book-length summarization in the era of llms. *arXiv preprint arXiv:2310.00785*.

Hyung Won Chung, Le Hou, Shayne Longpre, Barret Zoph, Yi Tay, William Fedus, Yunxuan Li, Xuezhi Wang, Mostafa Dehghani, Siddhartha Brahma, et al. 2024. Scaling instruction-finetuned language models. *Journal of Machine Learning Research*, 25(70):1-53.

Esin Durmus, He He, and Mona Diab. 2020. Feqa: A question answering evaluation framework for faithfulness assessment in abstractive summarization. *arXiv preprint arXiv:2005.03754*.

Alexander R Fabbri, Wojciech Kryscinski, Bryan McCann, Caiming Xiong, Richard Socher, and Dragomir Radev. 2021a. Summeval: Re-evaluating summarization evaluation. *Transactions of the Association for Computational Linguistics*, 9:391-409.

Alexander R Fabbri, Chien-Sheng Wu, Wenhao Liu, and Caiming Xiong. 2021b. Qafacteval: Improved qa-based factual consistency evaluation for summarization. *arXiv preprint arXiv:2112.08542*.

Tobias Falke, Leonardo FR Ribeiro, Prasetya Ajie Utama, Ido Dagan, and Iryna Gurevych. 2019. Ranking generated summaries by correctness: An interesting but challenging application for natural language inference. In *Proceedings of the 57th annual meeting of the association for computational linguistics*, pages 2214-2220.

Tanya Goyal, Junyi Jessy Li, and Greg Durrett. 2022. Snac: Coherence error detection for narrative summarization. *arXiv preprint arXiv:2205.09641*.

Philippe Laban, Tobias Schnabel, Paul N Bennett, and Marti A. Hearst. 2022. SummaC: Re-visiting nli-based models for inconsistency detection in summarization. *Transactions of the Association for Computational Linguistics*, 10:163-177.

Zheheng Luo, Qianqian Xie, and Sophia Ananiadou. 2023. Chatgpt as a factual inconsistency evaluator for text summarization. *arXiv preprint arXiv:2303.15621*.

Prasetya Ajie Utama, Joshua Bambrick, Nafise Sadat Moosavi, and Iryna Gurevych. 2022. Falsesum: Generating document-level nli examples for recognizing factual inconsistency in summarization. *arXiv preprint arXiv:2205.06009*.

Alex Wang, Richard Yuanzhe Pang, Angelica Chen, Jason Phang, and Samuel R. Bowman. 2022. SQuALITY: Building a long-document summarization dataset the hard way. In *Proceedings of the 2022 Conference on Empirical Methods in Natural Language Processing*, pages 1139-1156, Abu Dhabi, United Arab Emirates. Association for Computational Linguistics.

Jason Wei, Xuezhi Wang, Dale Schuurmans, Maarten Bosma, Fei Xia, Ed Chi, Quoc V Le, Denny Zhou, et al. 2022. Chain-of-thought prompting elicits reasoning in large language models. *Advances in neural information processing systems*, 35:24824-24837.

Seonghyeon Ye, Doyoung Kim, Sungdong Kim, Hyeonbin Hwang, Seungone Kim, Yongrae Jo, James Thorne, Juho Kim, and Minjoon Seo. 2023. Flask: Fine-grained language model evaluation based on alignment skill sets. *arXiv preprint arXiv:2307.10928*.

Yuheng Zha, Yichi Yang, Ruichen Li, and Zhiting Hu. 2023. Alignscore: Evaluating factual consistency with a unified alignment function. *arXiv preprint arXiv:2305.16739*.

Ming Zhong, Yang Liu, Da Yin, Yuning Mao, Yizhu Jiao, Pengfei Liu, Chenguang Zhu, Heng Ji, and Jiawei Han. 2022. Towards a unified multi-dimensional evaluator for text generation. *arXiv preprint arXiv:2210.07197*.

Liyan Tang, Igor Shalyminov, Amy Wing-mei Wong, Jon Burnsky, Jake W Vincent, Yu'an Yang, Siffi Singh, Song Feng, Hwanjun Song, Hang Su, et al. 2024b. Tofueval: Evaluating hallucinations of llms on topic-focused dialogue summarization. *arXiv preprint arXiv:2402.13249*.

Kyungjae Lee, Sangwoo Lee, Kung-Hsiang Huang, Varun Gangal, Meng-Fen Chiang, Heng Ji. 2024a. Can llms produce faithful explanations for fact-checking via multi-agent debate. *arXiv preprint*.

Saibo Geng, Jiaqi Li, Sihang Li. 2024. FABLES: Evaluating faithfulness and content selection in book-length summarization. *arXiv preprint*.

Si et al. 2023. (Referenced for debate-based annotation method.)

Manakul et al. 2023. (Referenced for LLM prompting strategies for faithfulness.)

Luo et al. 2023. (Referenced for LLM-based faithfulness evaluation.)

Maynez et al. 2020. (Referenced for entailment-based approaches.)

Gabriel et al. 2020. (Referenced for evaluation challenges in generation.)

Krishna et al. 2023. LongEval: Guidelines for human evaluation of faithfulness in long-form summarization. (Referenced for fine-grained evaluation encouraging inter-annotator agreement.)

Min et al. 2023. FActScore: Fine-grained atomic evaluation of factual precision in long form text generation. (Referenced for atomic claim-level evaluation.)

Kryscinski et al. 2019b. (Referenced for expert annotator protocols.)

Marshall et al. 2023. (Referenced for MTurk quality decline.)

Tang et al. 2024a. (Referenced for atomic claims showing limited benefit.)

Kim et al. 2024b. Subbiah et al. 2024. (Referenced for interpretation errors in narrative.)

Wang et al. 2022. (Referenced for long-document summarization datasets.)

Kryscinski et al. 2022. (Referenced for narrative summarization datasets.)

## Key Citations for Follow-up

1. **Kim et al. (2024a) - FABLES** - Evaluating faithfulness and content selection in book-length summarization. The best-performing automatic metric on STORYSUMM; directly relevant for evaluating long-form narrative faithfulness.

2. **Krishna et al. (2023) - LongEval** - Guidelines for human evaluation of faithfulness in long-form summarization. Foundational methodology for sentence-level faithfulness annotation that STORYSUMM builds on; provides evaluation protocol design patterns.

3. **Min et al. (2023) - FActScore** - Fine-grained atomic evaluation of factual precision. Pioneered claim-level decomposition for evaluation; applicable to story claim verification.

4. **Zha et al. (2023) - AlignScore** - Evaluating factual consistency with a unified alignment function. Trained metric that was tested on STORYSUMM; potentially useful as a component in story generation evaluation pipelines.

5. **Tang et al. (2024b) - Tofueval** - Evaluating hallucinations of LLMs on topic-focused dialogue summarization. Related benchmark for faithfulness in a different narrative-adjacent domain (dialogue); useful for understanding domain-specific evaluation challenges.
