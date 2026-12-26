# Codebook changelog

Versioning follows SemVer by analogy (no published precedent applies SemVer to a codebook): removing or redefining an emotion, scale, phase or relationship type is MAJOR; adding an optional field or category is MINOR; clarifying wording is PATCH. Every dataset records the codebook version and hash that coded it. A recode produces a new dataset version and a diff, never an overwrite.

## 0.9.0 (2026-12-26, pre-release)

- Documents the instrument used for Love Actually dataset 1.1.0: scene unit, three phases, eight emotions, the 0–5 scale, closeness and tension, relationship state, expressed and audience sentiment, six relationship types.
- Adds written definitions and scale anchors, drafted in this build from how the Love Actually scores read. They were not part of the original coding. Dave approved them on 2026-12-25. Two overlaps are to be tested by the double-code before 1.0.0: humour with audience sentiment, and anger / tension with the tension scale.
- Adds per-scene confidence (high, medium, low) as a coding rule. Love Actually 1.1.0 did not record it.
- 1.0.0 is frozen after film 2 and a blind double-code.
