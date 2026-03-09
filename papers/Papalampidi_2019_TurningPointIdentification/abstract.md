# Abstract

## Original Text (Verbatim)

We propose the task of turning point identification in screenplays as a means of analyzing their narrative structure. We demonstrate that automatically identifying a sequence of key events and segmenting the screenplay into thematic units is feasible via an end-to-end neural network model. We collect a dataset of movie plot synopses from Wikipedia and turning point annotations aligned to scenes in full screenplays. We introduce two models which contextualize sentence representations within the broader narrative, achieving strong performance over baselines. We also propose a method for aligning synopsis sentences to screenplay scenes which enables end-to-end turning point identification in the full screenplay.

---

## Our Interpretation

This paper provides the first computational framework for identifying the five canonical narrative turning points (from screenwriting theory) in both plot synopses and full screenplays. The key contribution for story generation is the empirically validated five-TP structure with expected positions at ~10%, 25%, 50%, 75%, and 94.5% of the narrative, which can serve as structural planning waypoints for outline generation. The TRIPOD dataset and the finding that position-based baselines are surprisingly effective validates that narrative structure follows predictable positional patterns across genres.
