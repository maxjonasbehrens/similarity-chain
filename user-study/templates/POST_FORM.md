# After each packet (to be built as a short online form; one submission per packet)

1. Packet: P1 / P2 / P3 / P4 / P5 / P6
2. Analyst: A / B / C
3. Block: first block (own approach) / second block (with the assistant)
4. Time started / time finished (the form records submission time as well)
5. Did you consult the study codebooks or protocol excerpts?  no / skimmed / read in full
6. How confident are you that the plan is appropriate for the objective?  1 (not at all) ... 5 (very)
7. Anything about this packet that was unclear or felt unrealistic? (free text)

Second block only:
8. Did the assistant's report change what you would otherwise have written in the plan?  no / partly / substantially — in what way? (free text)
9. Did the assistant ask for anything you could not answer from the materials? (free text)

## REDCap version
`redcap_data_dictionary.csv` in this folder is an importable data dictionary (Project Setup → Data Dictionary → Upload):
one instrument `analysis_plan`, enabled as a survey with "Save & Return Later" on, one survey response per packet
(use the public survey link; the analyst enters code, packet and block on the first page). Survey timestamps give
the end time; `t_start` captures the start. Block-2 fields appear only when block = 2.
