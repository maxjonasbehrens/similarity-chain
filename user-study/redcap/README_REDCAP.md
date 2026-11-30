# REDCap delivery of protocol v2 (built 2026-09-08 by `build_redcap.py`)

One REDCap project, one instrument `walkthrough` enabled as a survey, **one public survey link** for the mailing
list. Each response becomes a record; hidden calc fields derive the two packets from the record number
(`slot` = record number in a 12-cycle, `pkt_control` / `pkt_assisted` from the sealed 12-slot schedule), so
every block of 12 responses is balanced over packets and arms and N is open. No hosting, no API key, no tokens.

## Files
Only `data_dictionary.csv` and the two build scripts are in this repository. `build_redcap.py` (needs Python 3,
`pandoc` and `xelatex`) writes the dictionary, `records_import.csv` and `pdf/`; `build_redcap_xml.py` then writes
`walkthrough_project.xml`. Run them in this order from `user-study/redcap/`.

- `data_dictionary.csv`: 101 fields. Sections = survey pages: Before you start, Warm-up, Case 1, Case 2, Finally.
  Task text and descriptive table are inline HTML per packet, shown by branching on `pkt_control` / `pkt_assisted`.
  The specification tables (`templates/CHAIN_SPEC_*.md`) appear on the Case 2 page only, by task family.
- `walkthrough_project.xml`: the whole project (metadata + survey settings + records) for the XML upload.
- `records_import.csv`: the sealed 12-slot schedule (now baked into the calc fields; import not needed) (seed 20260908; each packet once per arm per
  round of six; no twin pair {P2,P3} or {P5,P6} to one person). Add a record 13 (e.g. 1 / 5) for the dry run.
- `pdf/P{1..6}_codebooks.pdf`: the codebooks per packet, attached to the task fields by hand (below).

Task wording here is the v2 wording (check plan, no time cap); `packets/P*/TASK.md` still carries v1's and is
left untouched because the agent-only pilot ran on it.

## Updating the project that already exists (revision 2, 2026-09-08)
The field set changed after three reviews of the participant view and the design decisions of 2026-09-08 (101 fields in the final dictionary). In the existing project:
Project Setup -> Data Dictionary -> upload `data_dictionary.csv` (development mode; the 13 records and their `pkt_*` values
stay, since those fields are unchanged). Then check in Online Designer that the PDF attachments on `c1_p*_task` /
`c2_p*_task` survived; re-attach the new PDFs from `pdf/` either way, their first page now repeats the table.
Survey settings are untouched by a dictionary upload. `walkthrough_project.xml` is rebuilt too, for a fresh project.

## Set-up from scratch, about 30 minutes
1. Create project -> "Upload a REDCap project XML file" -> `walkthrough_project.xml` (built by
   `build_redcap_xml.py` from the CSVs). Brings the fields, branching, action tags, survey settings (one section
   per page, Save & Return, enabled) and the 13 records (12 + dry-run 13) in one go. Check that import kept them
   (Online Designer: survey icon green; Record Status Dashboard: 13 rows). Fallback if the XML is refused:
   classic project, surveys on, Data Dictionary -> `data_dictionary.csv`, then step 4 by hand and step 5.
2. (covered by 1)
3. Online Designer -> `walkthrough` -> for each of the 12 descriptive fields `c1_p1_task` ... `c1_p6_task` and
   `c2_p1_task` ... `c2_p6_task`: edit -> Attach file -> the matching `P{n}_codebooks.pdf`.
4. The XML import does NOT switch surveys on (observed 2026-09-09). Project Setup -> Main project settings ->
   "Use surveys in this project?" -> Enable. Then Online Designer -> Enable survey on `walkthrough`. Survey settings: Question display format = **one section
   per page** (the `@NOW` fields time each page); **Hide the Previous Page button = yes** (no going back to case 1
   after seeing the list); Save & Return Later = on, without return code; Survey
   completion text = "Thank you. Your answers are recorded."; no "survey title" beyond "Two short cases".
5. (no record import needed; dry runs simply use the public link too)
6. Survey Distribution Tools -> **Public Survey URL** -> copy; that is the link for the mailing list. (Per-record
   links still work for dry runs: open a record -> form -> Survey options.)
7. Dry run via the public link: consent -> practice -> case 1 -> case 2 -> end; check that the P1 PDF opens, the grey
   extract appears on case 2 only, and `t1_start`, `t2_start`, `t_end` carry times. Note the record numbers of dry runs; they are excluded in scoring.
8. After the round: Data Exports -> raw CSV -> `raw/export_YYYY-MM-DD.csv` (gitignored). Then `score.py sheets`,
   `kappa`, `score` (see its docstring); the matrix it applies comes from `executor.R`.

Codebook opening is self-reported (`c*_codebooks`); REDCap does not log attachment downloads. Time is recorded (page
timestamps `t1_start`/`t2_start`/`t_end`, self-reported minutes) and reported as a cost, not budgeted. The agent skill is not part of the study; `app/` is not used.

Caveats of the public link: one person can submit twice (two records; keep the first); record numbers of
abandoned responses still consume a slot, so balance is approximate, not exact; the calc fields need the record
to exist, which it does from page 2 on (created when page 1 is submitted).
