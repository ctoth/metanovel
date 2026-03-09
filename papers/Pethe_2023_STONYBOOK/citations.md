# Citations

## Reference List

David Bamman, Ted Underwood, and Noah A. Smith. 2014. A Bayesian mixed effects model of literary character. In Proceedings of the 52nd Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers), pages 370-379, Baltimore, Maryland. Association for Computational Linguistics.

Stefan Behnel, Martijn Faassen, and Ian Bicking. 2005. lxml: Xml and html with python.

Frank Benford. 1938. The law of anomalous numbers. Proceedings of the American philosophical society, pages 551-572.

Steven Bird and Edward Loper. 2004. NLTK: The natural language toolkit. In Proceedings of the ACL Interactive Poster and Demonstration Sessions, pages 214-217, Barcelona, Spain. Association for Computational Linguistics.

Julian Brooke, Adam Hammond, and Graeme Hirst. 2015. GutenTag: an NLP-driven tool for digital humanities research in the Project Gutenberg corpus. In Proceedings of the Fourth Workshop on Computational Linguistics for Literature, pages 42-47, Denver, Colorado, USA. Association for Computational Linguistics.

Meri Coleman and Ta Lin Liau. 1975. A computer readability formula designed for machine scoring. Journal of Applied Psychology, 60(2):283.

Edgar Dale and Jeanne S Chall. 1948. A formula for predicting readability: Instructions. Educational research bulletin, pages 37-54.

Peter T Davis, David K Elson, and Judith L Klavans. 2003. Methods for Precise Named Entity Matching in Digital Collections. In 2003 Joint Conference on Digital Libraries, 2003. Proceedings., pages 125-127. IEEE.

Niels Dekker, Tobias Kuhn, and Marieke van Erp. 2019. Evaluating named entity recognition tools for extracting social networks from novels. PeerJ Computer Science, 5:e189.

Jesse Egbert and Michaela Mahlberg. 2020. Fiction-one register or two?: Speech and narration in novels. Register Studies, 2(1):72-101.

David Elson, Nicholas Dames, and Kathleen McKeown. 2010. Extracting social networks from literary fiction. In Proceedings of the 48th Annual Meeting of the Association for Computational Linguistics, pages 138-147, Uppsala, Sweden. Association for Computational Linguistics.

Adrian Groza and Lidia Corde. 2015. Information retrieval in folktales using natural language processing. In 2015 IEEE International Conference on Intelligent Computer Communication and Processing (ICCP), pages 59-66. IEEE.

HathiTrust Digital Library. https://www.hathitrust.org/.

Matthew Honnibal and Ines Montani. 2017. spaCy 2: Natural language understanding with Bloom embeddings, convolutional neural networks and incremental parsing. To appear.

Labiba Jahan and Mark Finlayson. 2019. Character identification refined: A proposal. In Proceedings of the First Workshop on Narrative Understanding, pages 12-18, Minneapolis, Minnesota. Association for Computational Linguistics.

Allen Kim, Charuta Pethe, Naoya Inoue, and Steve Skiena. 2021. Cleaning dirty books: Post-OCR processing for previously scanned texts. In Findings of the Association for Computational Linguistics: EMNLP 2021, pages 4217-4226, Punta Cana, Dominican Republic. Association for Computational Linguistics.

J Peter Kincaid, Robert P Fishburne Jr, Richard L Rogers, and Brad S Chissom. 1975. Derivation of new readability formulas (automated readability index, fog count and flesch reading ease formula) for navy enlisted personnel. Technical report, Naval Technical Training Command Millington TN Research Branch.

Quoc Le and Tomas Mikolov. 2014. Distributed Representations of Sentences and Documents. In International Conference on Machine Learning, pages 1188-1196. PMLR.

Christopher Manning, Mihai Surdeanu, John Bauer, Jenny Finkel, Steven Bethard, and David McClosky. 2014. The Stanford CoreNLP natural language processing toolkit. In Proceedings of 52nd Annual Meeting of the Association for Computational Linguistics: System Demonstrations, pages 55-60, Baltimore, Maryland. Association for Computational Linguistics.

G Harry Mc Laughlin. 1969. Smog grading-a new readability formula. Journal of reading, 12(8):639-646.

Lara McConnaughey, Jennifer Dai, and David Bamman. 2017. The labeled segmentation of printed books. In Proceedings of the 2017 Conference on Empirical Methods in Natural Language Processing, pages 737-747, Copenhagen, Denmark. Association for Computational Linguistics.

Charuta Pethe, Allen Kim, and Steve Skiena. 2020. Chapter Captor: Text Segmentation in Novels. In Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP), pages 8373-8383, Online. Association for Computational Linguistics.

Peng Qi, Yuhao Zhang, Yuhui Zhang, Jason Bolton, and Christopher D. Manning. 2020. Stanza: A python natural language processing toolkit for many human languages. In Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics: System Demonstrations, pages 101-108, Online. Association for Computational Linguistics.

Jack W Rae, Anna Potapenko, Siddhant M Jayakumar, Chloe Hillier, and Timothy P Lillicrap. 2019. Compressive transformers for long-range sequence modelling. arXiv preprint.

Ted Underwood. 2016. Metadata for English-language Literature in HathiTrust Digital Library Beyond 1923. https://github.com/tedunderwood/hathimetadata.

Hardik Vala, Stefan Dimitrov, David Jurgens, Andrew Piper, and Derek Ruths. 2016. Annotating characters in literary corpora: A scheme, the CHARLES tool, and an annotated novel. In Proceedings of the Tenth International Conference on Language Resources and Evaluation (LREC'16), pages 184-189, Portoroz, Slovenia. European Language Resources Association (ELRA).

Hardik Vala, David Jurgens, Andrew Piper, and Derek Ruths. 2015. Mr. bennet, his coachman, and the archbishop walk into a bar but only one of them gets recognized: On the difficulty of detecting characters in literary texts. In Proceedings of the 2015 Conference on Empirical Methods in Natural Language Processing, pages 769-774, Lisbon, Portugal. Association for Computational Linguistics.

## Key Citations for Follow-up

- **Bamman et al. (2014)** - "A Bayesian mixed effects model of literary character" -- The BookNLP pipeline is the closest prior work and primary comparison point; provides NLP-driven book analysis with character identification and quote attribution. Relevant for understanding the state of the art in novel annotation before STONYBOOK.

- **Elson et al. (2010)** - "Extracting social networks from literary fiction" -- Foundational work on extracting character interaction networks from novels, which STONYBOOK builds upon. Directly relevant to understanding character relationship dynamics in fiction.

- **Pethe et al. (2020)** - "Chapter Captor: Text Segmentation in Novels" -- The chapter/section detection method used by STONYBOOK. Relevant for any system that needs to understand novel structure at the chapter level.

- **Kim et al. (2021)** - "Cleaning dirty books: Post-OCR processing for previously scanned texts" -- The deduplication and OCR cleanup methodology underlying STONYBOOK's corpus quality. Relevant for building clean training corpora from digitized book collections.

- **Dekker et al. (2019)** - "Evaluating named entity recognition tools for extracting social networks from novels" -- Comparative evaluation of character identification approaches that contextualizes STONYBOOK's character identification choices.
