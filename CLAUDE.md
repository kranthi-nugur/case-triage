# Case Triage

## Goal
A simple Streamlit portal where the registry team can look through each department's case list and see which cases are pending.

## Folders
- `data/` - input and sample data
- `mockup/` - UI mockups to follow when building screens
- `skills/` - notes on how to handle specific tasks

## Preferences
- I'm vibe coding, so explain changes in plain language.
- Keep the code simple and ask before adding new libraries.
- Use only sample data, never real personal information.

## Rules
1. Sort cases by priority (P1 first), then by triage score (highest first).
2. "Pending" means the status is *Awaiting triage* or *Needs more info*.
3. The app suggests a route, but a person makes the decision.
4. Mark urgent cases with text as well as colour.
5. The app never edits the original CSV.

## Scoring weights
| Factor | Weight |
| --- | --- |
| Urgency / statutory deadline | 35 |
| Vulnerability & safety | 25 |
| Case age & SLA risk | 25 |
| Complexity | 15 |

P1 is 80 or more, P2 is 60-79, P3 is 40-59, P4 is under 40.
Overrides need a reason and are audited.

@skills/skills.md
