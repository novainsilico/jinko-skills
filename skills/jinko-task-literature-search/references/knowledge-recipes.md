# Knowledge Search Recipe

Prefer reviews and guidelines for broad questions; loosen publication type and
date constraints for landmark evidence.

## Angles

From the shared Entity Table:

- indexed topic: `<ENTITY>[mh] AND Review[pt]`;
- title/abstract mechanism: `<ENTITY>[tiab] AND (pathophysiology[tiab] OR mechanisms[tiab])`;
- related entity: `<ENTITY>[tiab] AND <RELATED_ENTITY>[tiab]`;
- optional venue or guideline angle using `[ta]` or `Practice Guideline[pt]`.

## Priority

Prioritize candidates supported by at least two of these signals; one signal is
medium priority, none is low:

- returned by multiple angles;
- title indicates a review, primer, pathogenesis, mechanism, guideline, or state-of-the-art overview;
- authoritative review venue;
- strong age-adjusted citation evidence.

Retain complementary high-quality reviews rather than collapsing them solely
because their topics overlap.
