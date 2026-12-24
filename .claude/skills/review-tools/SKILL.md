---
name: review-tools
description: Review whether the templates still use the best tools, and propose changes with evidence. Use when asked to review the tools, update the radar, or check the templates against current industry practice.
---

# Review the template's tools

`docs/radar.md` lists each choice and what would justify replacing it. Version bumps are automated by
`scripts/bump.py`, so this review is only about the choices themselves.

1. For every row, check primary sources: release notes, repository activity, deprecation notices and
   official docs. Treat blog posts as leads, not evidence.
2. Test each choice against its "Switch if" column. Popularity or novelty alone is not a reason.
   "No change" is a normal result.
3. If a switch looks justified, try it: change the template on a branch, then run `make check` and
   `make verify`. Update the decision records and cookbook it affects.
4. Update `docs/radar.md`: the review date, any new alternatives, and a line under Changes for each
   decision.
5. Report each proposed switch with its evidence, what it improves, what it costs existing projects
   that run `forge update`, and the test result.

Do not merge, tag or push. The user decides.
