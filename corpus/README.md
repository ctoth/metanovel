# Calibration corpus

Reference texts for Phase 1 detector calibration (plans/build-plan-2026-07-04.md §4, §8).

## public-domain/ (untracked; reproduce with)

```
curl -sL -o pride-and-prejudice.txt   https://www.gutenberg.org/files/1342/1342-0.txt
curl -sL -o heart-of-darkness.txt     https://www.gutenberg.org/files/219/219-0.txt
curl -sL -o hound-of-baskervilles.txt https://www.gutenberg.org/files/2852/2852-0.txt
```

Registers: Austen = dialogue-heavy social (127K words, novel-length),
Conrad = dense literary (38K), Doyle = plot-driven mystery (59K).

## Thrawn trilogy (untracked, copyrighted — local only)

`thrawn_markdown/` at repo root: per-chapter markdown + manifest.json for all three
Zahn novels (~600K words), produced by scripts/dump_document_sections.py from the
epubs in `Thrawn/`. Primary calibration ground truth: register-matched to the
project's target genre, and the corpus the novel-knowledge extraction work
(notes-propstore-quire-family-contracts-2026-05-10.md) targets.

Human reference bands computed from these texts are stored under
`reports/calibration/` (tracked) so the corpus itself is only needed to recompute.
