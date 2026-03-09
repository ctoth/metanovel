# Abstract

## Original Text (Verbatim)

This paper does not contain a traditional abstract section. The introduction (Section 1) serves as the abstract, opening with:

"The last ten years have seen a significant increase in computationally relevant research seeking to build models of narrative and its use. These efforts have focused in and/or drawn from a range of disciplines, including narrative theory (Bal, 1997; Chatman, 1980; Ryan, 1991; Herman, 2007), game studies (Jenkins, 2004), computational linguistics (Elson & McKeown, 2010), cognitive psychology (Zwaan & Radvansky, 1998; Magliano, Dijkstra, & Zwaan, 1996; Gerrig, 1993), film studies (Branigan, 2005), multi-agent architectures (Osborn, 2002), and others."

The paper then describes its scope: reviewing plan-based approaches that address "the generation of story, discourse and interactivity in narratives," noting that "planning representations have offered significant promise in modeling plot structure" and equally importantly, "their ability to be used by intelligent algorithms in the automatic creation of plot lines."

---

## Our Interpretation

This survey paper systematically maps AI planning formalisms (STRIPS, POCL, HTN, IPOCL, CPOCL) to narrative generation challenges across three dimensions: story-level problems (coherence, character motivation, conflict), discourse-level problems (suspense, surprise, foreshadowing, visual narration), and interactive narrative problems (the narrative paradox, character autonomy vs. plot control, plan mediation). It serves as the theoretical bridge between classical AI planning and modern narrative generation, providing the formal vocabulary and conceptual framework that underpin the plan-then-write architectures now dominant in the LLM era. For the metanovel project, this paper is essential background for understanding why hierarchical outlining works, what formal properties a "good" story plan should have, and how conflict, suspense, and character motivation can be modeled as planning constraints rather than ad-hoc prompt engineering.
