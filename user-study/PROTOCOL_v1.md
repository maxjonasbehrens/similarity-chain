# Analyst walkthrough — protocol (written 2026-09-03, before any session)

**Purpose.** Show transfer of the instrument: whether the similarity chain, in the hands of biostatisticians who did not build it, reaches the answers the plasmode grids established, and where it breaks. Three analysts; this is a structured walkthrough that reports what happened, not an estimate of rates. The premise ("analysts run the convenient check") is not measured here; Study A (corpus) carries it.

**Design.** Six packets (`packets/`), four pooling and two meta-analysis, generated from the §5 plasmodes by `build_packets.R` with a sealed key (`KEY.md`). Deliverable per packet: a one-page statistical analysis plan on a standard template (`templates/SAP_TEMPLATE.md`) and a short form. Within-person comparison: Block 1 unaided (own practice), then a ten-minute introduction, then Block 2 with the agent skill. Block order is fixed (unaided first) so that learning the chain cannot contaminate usual practice; the order confound is named in the write-up. Packets are counterbalanced so that every packet is seen in both arms:

| Analyst | Block 1, unaided | Block 2, with the agent |
|---|---|---|
| A | P1, P2, P5 | P3, P4, P6 |
| B | P3, P4, P6 | P1, P2, P5 |
| C | P2, P3, P5 | P1, P4, P6 |

Each block mixes pooling and meta-analysis packets. Session about 3.5 h, remote or in person, pausable.

**Materials given to participants.** `README_PARTICIPANT.md`, the packets, the templates. Never `KEY*`. Wording avoids "similarity", "compatibility" and "check"; the SAP template uses standard headings only. Participants are told that some packets contain nothing needing special handling and that the data are modified public data.

**The agent arm.** The similarity-chain skill, synced to the 17-task catalogue of the manuscript, frozen at a recorded model and version, served through the Hermes bot (transcripts logged) or a Claude Project. Participants paste codebook text and answer its questions; its specification report is saved with the SAP.

**Pilot, before any session.** Every packet run through fresh agent instances 20 times, unaided of any human. Purposes: find ambiguous codebooks and broken packets; measure the instrument's own reliability (share of runs reaching the key's verdict class) as a number the paper reports beside the three humans.

**Scoring.** `rubric.md`, two raters blind to arm, agreement reported. Per packet and arm: verdict class, revealing check named (0/1/2), codebook fact cited, assumptions stated, correct against key, time, codebook use.

**Expectations stated in advance** (three people; reported as met or not, not tested):
- E1. With the agent, every declared or structural difference (P2, P4, P6) is identified in the SAP with a remediation, exclusion or stated assumption. Unaided, at least one analyst pools P2's donors without addressing the 3-month outcome.
- E2. P3 (undocumented) is identified by nobody in either arm; the agent arm records outcome timing as an assumption, the unaided SAPs do not mention it.
- E3. P5 (harmless equating) is pooled in both arms; at least one unaided SAP restricts to HAM-D trials or excludes the BDI-II trials (over-caution).
- E4. P1 (clean): no exclusions on similarity grounds in either arm.
- E5. Codebook facts are cited in more agent-arm SAPs than unaided SAPs (9 each).
- E6. Agent-arm packets take longer; reported as a cost.

**Reporting.** One table, packets as rows, Analyst A/B/C by arm as columns (verdict letter, R2, R5), the pilot reliability per packet, the six expectations met or not, and debrief quotes. Limitations: three analysts; unaided arm is attentive practice with documentation to hand, a ceiling for usual practice; intention (a plan) rather than action (an analysis); block order fixed.

**Prerequisites.** Skill synced and frozen; consent note; two raters; schedule.

**Amendment 2026-09-03 (during the agent-only pilot, budget-driven).** The pilot was pre-stated at 20 fresh agent
runs per packet. After 39 scored runs the account's session limit made 20 unaffordable; the first author set the target to
10 per packet (60 runs). The change was made on cost grounds, with the interim scorecard already stable across all
six packets (no packet's verdict pattern changed between runs 1-4 and 5-7); it is recorded here so the reported
reliability is read as n = 10, not n = 20.

**Pilot reliability, to be reported beside the three humans (2026-09-03, n = 10 per packet, Sonnet 5):**
correct against the key P1 9/10, P2 10/10, P3 1/10 (by design), P4 10/10, P5 10/10, P6 10/10; false refusals
2/60; task match 60/60; the real APOE anomaly flagged in 18/30 runs where visible. Full table: `pilot/PILOT_RESULTS.md`.
