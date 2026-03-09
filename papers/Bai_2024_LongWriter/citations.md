# Citations

## Full Reference
Yushi Bai, Jiajie Zhang, Xin Lv, Linzhi Zheng, Siqi Zhu, Lei Hou, Yuxiao Dong, Jie Tang, Juanzi Li. "LongWriter: Unleashing 10,000+ Word Generation from Long Context LLMs." arXiv preprint arXiv:2408.07055, 2024.

## Key Citations for Follow-up

### Models and Training Used
- **GLM-4** (Team GLM et al., 2024) - ChatGLM family, base model for LongWriter-9B. arXiv:2406.12793
- **Llama 3.1** (Dubey et al., 2024) - Base model for LongWriter-8B
- **GPT-4o** (OpenAI, 2024a) - Used for AgentWrite data generation and as evaluation judge
- **Claude 3.5 Sonnet** (Anthropic, 2024) - Baseline comparison, best proprietary on length following
- **Suri-I-ORPO** (referenced as ORPO-trained model) - Mentioned as only prior model aligned for long-form output

### Context Extension Methods (complementary to this work)
- Xiong et al., 2024 - Effective long-context scaling of foundation models (NAACL)
- Reid et al., 2024 - Gemini 1.5 (unlocking multimedia understanding across millions of tokens)
- Chen et al., 2023a - Extending context window via positional interpolation
- Chen et al., 2023b - LongLoRA: efficient fine-tuning of long-context LLMs
- Zhang et al., 2024a - Soaring from 4k to 400k context with activation beacon
- Han et al., 2023 - LM-infinite: on-the-fly length generalization

### Alignment and Training Techniques
- Rafailov et al., 2024 - DPO (Direct Preference Optimization) - used for final alignment
- Burns et al., 2023 - Weak-to-strong generalization
- Tunstall et al., 2023 - Zephyr: direct distillation of LM alignment
- Yuan et al., 2024 - Following length constraints in instructions
- Wallace et al., 2024 - Instruction hierarchy for privileged instructions

### Agent/Decomposition Approaches
- Wu et al., 2023 - AutoGen: multi-agent conversation framework
- Qian et al., 2023 - Communicative agents for software development (ChatDev)
- Saha et al., 2024 - Model evaluation agents
- Wei et al., 2022 - Chain-of-thought prompting
- Yao et al., 2024 - Tree of Thoughts

### Evaluation
- Zheng et al., 2024 - LLM-as-a-judge (MT-Bench and Chatbot Arena)
- Bai et al., 2024b - LLM as benchmark foundation models

### Long Text Data
- Zhao et al., 2024 - WildChat: 1M ChatGPT interaction logs
- Chen et al., 2024a - Long context is not long at all (prospector of long-dependency data)
- Fu et al., 2024 - Data engineering for scaling LMs to 128K context
- Yu et al., 2024 - Distilling system 2 into system 1

### Writing-Specific
- Wang et al., 2024 - Weaver: Foundation models for creative writing (arXiv:2401.17268) -- IN COLLECTION
- He et al., 2024 - From complex to simple: multi-constraint complex instruction following
- Sun et al., 2024 - Conifer: constrained instruction-following
- Xiao et al., 2023 - Efficient streaming LMs with attention sinks

### Already in Collection
- Wang_2024_Weaver (Weaver: Foundation models for creative writing)
