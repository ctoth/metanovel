# Citations

## Reference List

Baichuan. 2023. Baichuan 2: Open large-scale language models. *arXiv preprint arXiv:2309.10305*.

Amanda Bertsch, Uri Alon, Graham Neubig, and Matthew R. Gormley. 2023. Unlimiformer: Long-range transformers with unlimited length input. *CoRR*, abs/2305.01625.

Aydar Bulatov, Yuri Kuratov, and Mikhail Burtsev. 2022. Recurrent memory transformer. *NeurIPS*.

Rewon Child, Scott Gray, Alec Radford, and Ilya Sutskever. 2019. Generating long sequences with sparse transformers. *CoRR*, abs/1904.10509.

Krzysztof Marcin Choromanski, Valerii Likhosherstov, David Dohan, Xingyou Song, Andreea Gane, Tamas Sarlos, Peter Hawkins, Jared Quincy Davis, Afroz Mohiuddin, Lukasz Kaiser, David Benjamin Belanger, Lucy J. Colwell, and Adrian Weller. 2021. Rethinking attention with performers. *ICLR*.

Zihang Dai, Zhilin Yang, Yiming Yang, William W Cohen, Jaime Carbonell, Quoc V Le, and Ruslan Salakhutdinov. 2018. Transformer-xl: Language modeling with longer-term dependency.

Angela Fan, Mike Lewis, and Yann N. Dauphin. 2018. Hierarchical neural story generation. In *Proceedings of the 56th Annual Meeting of the Association for Computational Linguistics, ACL 2018, Melbourne, Australia, July 15-20, 2018, Volume 1: Long Papers*, pages 889-898. Association for Computational Linguistics.

Angela Fan, Mike Lewis, and Yann N. Dauphin. 2019. Strategies for structuring story generation. In *ACL (1)*, pages 2650-2660. Association for Computational Linguistics.

Rujun Han, Hong Chen, Yufei Tian, and Nanyun Peng. 2022. Go back in time: Generating flashbacks in stories with event temporal prompts. *NAACL-HLT*, pages 1450-1470.

hiyouga. 2023. Llama factory. https://github.com/hiyouga/LLaMA-Factory.

Nikita Kitaev, Lukasz Kaiser, and Anselm Levskaya. 2020. Reformer: The efficient transformer. In *ICLR*. OpenReview.net.

Xuanqing Liu, Hsiang-Fu Yu, Inderjit S. Dhillon, and Cho-Jui Hsieh. 2020. Learning to encode position for transformer with continuous dynamical model. In *ICML*, volume 119 of *Proceedings of Machine Learning Research*, pages 6327-6335. PMLR.

Ofir Press, Noah A. Smith, and Mike Lewis. 2022. Train short, test long: Attention with linear biases enables input length extrapolation. In *ICLR*. OpenReview.net.

Jiezhong Qiu, Hao Ma, Omer Levy, Wen-tau Yih, Sinong Wang, and Jie Tang. 2020. Blockwise self-attention for long document understanding. In *EMNLP (Findings)*, volume EMNLP 2020 of *Findings of ACL*, pages 2555-2565. Association for Computational Linguistics.

Manfred Stede. 1996. Scott r. turner, the creative process. A computer model of storytelling and creativity. hillsdale, NJ: lawrence erlbaum, 1994. ISBN 0-8058-1576-7, L49.95, 298 pp. *Nat. Lang. Eng.*, 2(3):277-285.

Xiaofei Sun, Jiaan Wang, Meng Yuan, Jove Li, et al. 2022. Long text generation via hierarchical planning. In *EMNLP*.

Bowen Tan, Zichao Yang, Maruan Al-Shedivat, Eric P. Xing, and Zhiting Hu. 2021. Progressive generation of long text with pretrained language models. *Proceedings of the International Conference on Machine Learning (ICML)*.

Sinong Wang, Belinda Z. Li, Madian Khabsa, Han Fang, and Hao Ma. 2020. Linformer: Self-attention with linear complexity. *CoRR*, abs/2006.04768.

Guoying Wang, Von Ma, Elize Lin, and Elling Tsang. 2019. R transformer: Recurrent neural network enhanced transformer. *CoRR*, abs/1907.05572.

Jingjing Xu, Xuancheng Ren, Yi Zhang, Qi Zeng, Xiaoyan Cai, and Xu Sun. 2018. A skeleton-based model for promoting coherence among sentences in narrative story generation. In *EMNLP*, pages 4306-4315. Association for Computational Linguistics.

Xu. 2023. CoSENT pre-trained model for Chinese text similarity.

Kevin Yang, Dan Klein, Nanyun Peng, and Yuandong Tian. 2022. DOC: Improving long story coherence with detailed outline control. In *Proceedings of the 60th Annual Meeting of the Association for Computational Linguistics*, pages 3462-3479. Association for Computational Linguistics.

Kevin Yang, Dan Klein, Nanyun Peng, and Yuandong Tian. 2023. RE3: Generating longer stories with recursive reprompting and revision. In *EMNLP*.

Lili Yao, Nanyun Peng, Ralph Weischedel, Kevin Knight, Dongyan Zhao, and Rui Yan. 2019. Plan-and-write: Towards better automatic storytelling. In *AAAI*, pages 7378-7385. AAAI Press.

Muru Zhang, Ofir Press, William Merrill, Alisa Liu, and Noah A Smith. 2023. How language model hallucinations can snowball. *arXiv preprint*.

Daiyu Zhou, Lianxin Jiang, and Hanwen Zhang. 2023. Recurrentgpt: Interactive generation of (arbitrarily) long text. *arXiv preprint arXiv:2305.13304*.

Daiyu Zhou, Lianxin Jiang, Yu He, et al. 2023. Improving long story generation via hierarchical planning.

Haohan Zaheer, Manzil Guru, Devendra Sachan, Julien Pernet, etc. 2020. Big bird: Transformers for longer sequences. *NeurIPS*.

## Key Citations for Follow-up

- **Yang et al. (2022) - DOC**: Primary baseline for hierarchical outline-based long story generation. Directly comparable to Ex3's approach and used as evaluation reference. Relevant for understanding the outline-then-write paradigm that Ex3 extends.

- **Zhou et al. (2023) - RECURRENTGPT**: Recurrent generation method for producing arbitrarily long novels step by step. Key baseline showing an alternative (non-hierarchical) approach to long-form generation. Relevant for comparing scalable generation strategies.

- **Fan et al. (2018) - Hierarchical neural story generation**: Foundational work on hierarchical story generation from ACL 2018. Established the plan-then-write paradigm that subsequent work (including Ex3) builds upon.

- **Fan et al. (2019) - Strategies for structuring story generation**: Follow-up work on structural strategies for story generation. Relevant for understanding different approaches to imposing narrative structure.

- **Xu et al. (2018) - Skeleton-based model for narrative coherence**: Proposes extracting skeleton (key events) to promote coherence in narrative generation. Relevant to Ex3's approach of extracting structure from existing narratives.
