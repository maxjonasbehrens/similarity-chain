# User study

Materials, code and aggregated results of the user study reported in the paper.
The study ran under protocol v2 (`PROTOCOL.md`). A first design (v1,
`PROTOCOL_v1.md`) was withdrawn before any participant was recruited; only an
agent-only pilot ran under it. The v1 files are kept because the v2 protocol
refers to them.

## Files of the study as it ran (v2)

| Path | What it is |
|---|---|
| `PROTOCOL.md` | Protocol v2 with dated notes on every later decision |
| `packets/` | The six cases shown to participants (task text, codebooks, aggregated tables) |
| `KEY.md`, `KEY_numbers.json` | The injected differences per packet and their known consequences |
| `templates/CHECK_PLAN.md` | The check-plan form |
| `templates/CHAIN_SPEC_pool.md`, `CHAIN_SPEC_meta.md` | The plain-language specification given in the assisted arm |
| `templates/CHAIN_SPEC_*_verbatim.md`, `CHAIN_SPEC_audit.md` | The verbatim catalog entries and the audit of the plain-language rendering |
| `templates/POST_FORM_v2.md` | Form items after each case |
| `redcap/` | The survey as fielded: data dictionary and build scripts (see `redcap/README_REDCAP.md`) |
| `RATER_GUIDE.md` | Guide for the two raters who mapped check-plan rows to check classes |
| `build_packets.R`, `executor.R`, `precision.R` | Packet generation and the computed scoring matrix |
| `score.py`, `uptake.py`, `counterfactual.py` | Scoring scripts; they need the participants' check plans, which are not public |
| `scoring/`, `executor/` | Aggregated results |

The consent text that participants saw is the field `consent_note` in
`redcap/data_dictionary.csv`.

## Files of the withdrawn first design (v1)

`PROTOCOL_v1.md`, `README_PARTICIPANT.md`, `rubric.md`,
`templates/CONSENT.md`, `templates/SAP_TEMPLATE.md`, `templates/POST_FORM.md`,
`templates/DEBRIEF_GUIDE.md` and `templates/redcap_data_dictionary.csv`. No
participant saw these files.

## Known deviations

In packet P4, the donor codebooks state the cut of the collapsed motor score
one level higher than the data. In packet P5, the map is a smooth monotone
function chosen for the study. `scoring/expectations.json` reports E3 as met,
although no participant received packet P3; the paper reports it as not
testable.

## Hashes

`PROTOCOL.md` records SHA-256 hashes of `score.py`, `counterfactual.py`,
`uptake.py` and `executor.R`. These four files are deposited unchanged.
