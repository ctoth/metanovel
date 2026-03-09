# The Content Characteristics of Best-Selling Novels

**Authors:** John Harvey
**Year:** 1953 (based on 1949 PhD dissertation)
**Venue:** Public Opinion Quarterly, Vol. 17, No. 1, Spring 1953, pp. 91-114
**DOI:** 10.1086/266441

## One-Sentence Summary
Empirical content analysis of 22 matched pairs of best-selling vs. poor-selling novels (1930-1946) identifying that emotional intensity, character warmth, sentimental themes, and readability are the strongest content predictors of commercial success, achieving 82% classification accuracy via discriminant function analysis.

## Problem Addressed
Prior approaches to explaining best-seller success were either subjective (literary critics' opinions), too narrow (studying single novels), or focused on non-content factors (publicity, marketing). No rigorous empirical study had isolated which *content* variables differentiate best sellers from poor sellers while controlling for publicity factors.

## Key Contributions
- Developed a systematic content analysis framework with six variable groups (Action, Emotion, Personalities, Plot Themes, Romanticization, Simplicity) totaling ~1,247 variables, reduced to 16 significant discriminators
- Created a matched-pair experimental design controlling for publicity factors (advertising, book club selection, review wordage, author prestige, serialization, etc.) to isolate content effects
- Identified emotion as the single most important content group, with specific variables: sentimentality, sensationalism, character affection, and emotional intensity
- Developed discriminant function formulas achieving 82% correct classification of novels as best or poor sellers using just 3 content variables (readability + sentimental theme + character affection)
- Found that adding two non-content variables (prior publication date, wordage) to content variables raised prediction to 82% with the 1-4-7-9-15 formula

## Methodology
1. **Sample**: 22 matched pairs of novels (best seller + poor seller), published 1930-1946, matched on major theme, geographic setting, historic setting, similar major characters, publicity factors, and publication date (within 5 years)
2. **Best seller definition**: Top 10 annual novels per Alice Hackett's *Fifty Years of Best Sellers* or Publishers Weekly annual lists
3. **Poor seller definition**: Novel not appearing on best seller lists, matched with at least 4:1 sales ratio separation (measured via Publishers Weekly chart scores)
4. **Sampling**: 30 randomly selected pages per novel (~10,000 words), using Tippett random number tables
5. **Variables**: ~510 sampled + remainder measured for whole novel; sourced from literary critics, Krieg/Muller/Lenrow analytical outlines, and author observations
6. **Analysis**: Fisher discriminant function technique to find variable combinations that best classify novels as best or poor sellers; split-half reliability testing

## Key Variables (The Six Groups)

### a. Action (15 variables, 0 survived)
- Movement frequency per character, per 100 lines
- Scene shifts, setting changes
- Character attention shifts per page
- **None survived the analysis** -- action variables did not discriminate

### b. Emotion (54 variables, 10 survived -- most important group)
- Amount and kind of emotion expressed
- Basic emotions per character (unhappiness, love, anger)
- Frequency of emotion change
- Percentage of lines with emotional charge
- Emotion scored at two intensity levels

### c. Personalities of Major Characters (75 variables, 9 survived)
- Age, education, nationality, social status
- Social traits, morals, prominence
- Five key character categories: central male, his best friend, central female, her best friend, villain

### d. Plot Themes (350 variables, 2 survived)
- From Lenrow's ~350 theme taxonomy
- Categories: entertainment/escape, individual/personal environment, social environment
- Only sentimental theme and moralizing theme survived

### e. Romanticization (50 variables, 0 survived)
- Character wealth/poverty extremes
- Income contrast (beginning vs. end)
- Physical attractiveness, moral perfection
- Luxury/poverty of setting
- Fortuitous events
- **None survived the analysis**

### f. Simplicity (32 variables, 1 survived)
- Total wordage, average chapter length
- Abstract idea word frequency
- Lines and paragraphs per 100 words
- Readability (Flesch)
- Number of Lenrow themes (plot simplicity)
- **Only readability survived**

## Parameters

| Name | Code | Direction | Notes |
|------|------|-----------|-------|
| Readability (Flesch) | 1 | + (higher = best seller) | Easier reading predicts best seller |
| Average chapter wordage | 2 | + (longer = best seller) | Longer chapters in best sellers |
| Recency of events | 3 | mixed | Recent settings slightly favor best sellers |
| Sentimental theme | 4 | + (more = best seller) | Sentimental themes predict success |
| Moralizing theme | 5 | 0 (mostly neutral) | 15 pairs showed no difference |
| Sensationalism (exclamation points) | 6 | + (more = best seller) | More exclamatory prose in best sellers |
| Affectionate attitude toward others | 7 | + (more = best seller) | Central male showing affection predicts success |
| Respectful attitude toward others | 8 | - (less = best seller) | Less respectful attitude in best sellers |
| Total level 1 emotion | 9 | + (more = best seller) | More moderate emotional expression |
| Total unhappiness (both levels) | 10 | + (more = best seller) | More unhappiness in best sellers |
| Unhappiness level 1 (less intense) | 11 | + (more = best seller) | Moderate unhappiness predicts success |
| Total anger (both levels) | 12 | + (more = best seller) | More anger expression in best sellers |
| Anger level 2 (more intense) | 13 | - (less = best seller) | Less intense anger in best sellers |
| Anger level 1 (less intense) | 14 | + (more = best seller) | Moderate anger predicts success |
| Prior publication date | 15 | + (first to market) | Being published first on theme helps |
| Wordage of novel | 16 | mixed | Longer novels slightly favor best sellers |

## Best Discriminant Formulas (Table 8)

| Variables | % Correct Prediction |
|-----------|---------------------|
| 1-4-15 (Readability + Sentimental theme + Prior pub date) | 82% |
| 4-7-15 (Sentimental theme + Affection + Prior pub date) | 82% |
| 1-4-7-9-15 (Readability + Sentimental + Affection + Emotion + Prior pub) | 82% |
| 1-4-7-15 (Readability + Sentimental + Affection + Prior pub) | 80% |
| 1-3-4-7-15 | 80% |
| 4-15 (Sentimental theme + Prior pub date) | 77% |
| 1-4-7-9 (content only) | 77% |
| 4-7-9-16 | 77% |

Best content-only formula: **1-4-7-9** (Readability + Sentimental theme + Affection + Total emotion) = **77%** correct.

## Figures of Interest
- **Fig 1 (page 16/106):** Bar chart showing how the matching procedure reduced pairs from ~230 to 22 as each control factor was applied (time period -> theme -> 4:1 sales ratio + 5-year interval -> publicity factors -> wordage + publication order + review favorability)

## Results Summary
- Of ~1,247 initial variables across 6 groups, only **16 survived** the 50% criterion
- **Emotion** was by far the most important group (10 of 16 surviving variables)
- **Action** and **Romanticization** groups produced zero discriminating variables
- Best content-only formula (4 variables) correctly classified **77%** of novels
- Adding non-content variables (prior publication date, wordage) raised this to **82%**
- The formula was validated via split-half method: 77% on better-matched pairs, 73% on poorer-matched pairs
- Statistical significance tested via chi-square; approximately one-third of formulas eliminated for failing 95% confidence threshold

## Key Findings on What Makes Best Sellers
1. **Emotion is the primary ingredient**: More sentimentality, more sensationalism, more character affection, more unhappiness, more anger (but at moderate rather than extreme levels)
2. **Readability matters**: Easier-to-read prose (higher Flesch score) predicts best sellers
3. **Moderate emotional intensity**: Level 1 (moderate) emotions predict success better than level 2 (extreme) emotions; intense anger is actually negatively associated
4. **Warm, affectionate male protagonists**: Central male characters who show affection toward other characters predict success; respectful (more formal/distant) attitudes are negatively associated
5. **Sentimental themes**: Sentimental plot themes predict success; moralizing themes do not differentiate
6. **Action doesn't matter**: None of the 15 action variables discriminated between best and poor sellers
7. **Romanticization doesn't matter**: None of the 50 romanticization variables (wealth, beauty, fortune) discriminated

## Limitations
- Small sample size (22 pairs) limits statistical power
- Limited to novels published 1930-1946
- Analysis required 100-150 hours per novel, severely constraining sample size
- 30-page random sampling may miss variables requiring full-novel reading
- Matching procedure was imperfect (some pairs more closely matched than others)
- Only content and publicity factors studied; author, publisher, societal, and reader factors not examined
- Publication date (non-content variable) was one of the strongest predictors, suggesting timing/market effects may matter as much as content
- The discriminant function classifies binary (best vs. poor) rather than predicting sales magnitude

## Testable Properties
- Best sellers should score higher on Flesch readability than poor sellers in same genre/theme
- Best sellers should contain more emotional content (especially moderate-intensity emotions) per page
- Central male characters in best sellers should display more affectionate attitudes toward other characters
- Sentimental themes should appear more frequently in best sellers than matched poor sellers
- Action frequency (scene changes, character movements) should NOT differentiate best from poor sellers
- Romanticization variables (character wealth extremes, physical attractiveness emphasis) should NOT differentiate
- A 3-variable formula (readability + sentimental theme + character affection) should correctly classify >75% of matched novel pairs

## Relevance to Project
This paper provides empirically grounded parameters for what content characteristics distinguish commercially successful novels from unsuccessful ones, directly applicable as quality targets or evaluation criteria for generated fiction. The finding that emotional intensity (especially moderate, warm emotions from protagonists) and readability are the strongest predictors -- while action and romanticization are irrelevant -- provides concrete guidance for story generation systems: optimize for emotional warmth, readability, and sentimental resonance rather than plot action density or romanticized elements. The six-group variable taxonomy (Action, Emotion, Personalities, Plot Themes, Romanticization, Simplicity) could serve as an evaluation framework for generated stories.

## Open Questions
- [ ] How well do these 1930-1946 findings transfer to contemporary fiction markets?
- [ ] Would the emotion-dominance finding hold across genres (romance, thriller, literary fiction)?
- [ ] Could the 16 surviving variables be operationalized as automated metrics for evaluating generated stories?
- [ ] How does the readability finding interact with genre expectations (literary fiction typically has lower readability)?

## Related Work Worth Reading
- Berreman, J.V.M., "Factors Affecting the Sale of Modern Books of Fiction" (1940 PhD, Stanford) -- predecessor study focusing on publicity factors, correlation +.77 with sales
- Mott, Frank Luther, *Golden Multitudes: The Story of Best Sellers in the U.S.* (1947) -- historical approach
- Hicks, Granville, "The Mystery of the Best Seller," *The English Journal* 23 (Oct 1934) -- literary critic approach
- Kappel, Joseph W., "Book Clubs and the Evaluation of Books," *Public Opinion Quarterly* 12 (1948) -- literary quality of best sellers
- Hackett, Alice, *Fifty Years of Best Sellers, 1895-1945* (1945) -- the data source for best seller identification
