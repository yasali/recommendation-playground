# Tiny fixture learning record

Status: prediction pending; software fixture authored, learner interpretation unassessed.
Fixture: `tests/fixtures/tiny/` (`tiny-synthetic-v1`).

## Before inspecting the reference answers

At origin `T=100`, list the catalogue IDs, user 1's seen IDs and eligible IDs. Explain
why movie 30 is excluded for user 1 despite a low rating, and why movies 70 and 80
are absent. Then predict the popularity order for user 6 and one count tie.

The earlier three-movie checkpoint was asked but the learner answered “continue,” so no
prediction or understanding is attributed to them. The fixture's `cases.json` contains
agent-calculated reference answers, not learner predictions. If desired, make the above
prediction before opening that file; it remains a useful learning step even though the
fixture has been written.

| Evidence | Learner observation |
| --- | --- |
| Prediction before fixture execution | Pending |
| Command executed and actual output | Pending |
| Explanation in learner's own words | Pending |
| What still needs practice | Temporal catalogue/seen boundary, pending assessment |

Next: inspect the committed synthetic files and explain one eligible set and the raw-archive
custody risk. Only then mark T004 learning evidence; a later task will implement parsing.
