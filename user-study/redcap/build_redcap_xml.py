#!/usr/bin/env python3
"""Wrap data_dictionary.csv + records_import.csv into a REDCap project XML (CDISC ODM 1.3.1 with REDCap
extensions), the format of REDCap's own 'Project XML' export. Creates the project with the survey enabled and
the 12 + 1 records pre-assigned. Run build_redcap.py first. Attachments (codebook PDFs) are not carried by ODM."""
import csv, pathlib, datetime
from xml.sax.saxutils import escape, quoteattr as qa

OUT = pathlib.Path(__file__).resolve().parent
rows = list(csv.DictReader(open(OUT / "data_dictionary.csv")))
recs = list(csv.DictReader(open(OUT / "records_import.csv"))) + [{"record_id": "13", "pkt_control": "1", "pkt_assisted": "5"}]
FORM, TITLE = "walkthrough", "Two short cases"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
meta_oid = "Metadata.Walkthrough_" + now[:10].replace("-", "") + "_0000"

FT = {"text": "text", "notes": "textarea", "radio": "radio", "descriptive": "descriptive", "calc": "calc"}
def datatype(r):
    v = r["Text Validation Type OR Show Slider Number"]
    if v == "integer" or r["Field Type"] == "calc": return "float"
    if v.startswith("datetime"): return "datetime"
    return "text"

# item groups: one per section (REDCap export convention)
groups, cur = [], None
for r in rows:
    if r["Section Header"] or cur is None:
        cur = {"oid": f"{FORM}.{r['Variable / Field Name']}", "items": []}; groups.append(cur)
    cur["items"].append(r)

x = []
x.append('<?xml version="1.0" encoding="UTF-8" ?>')
x.append(f'<ODM xmlns="http://www.cdisc.org/ns/odm/v1.3" xmlns:ds="http://www.w3.org/2000/09/xmldsig#" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:redcap="https://projectredcap.org" xsi:schemaLocation="http://www.cdisc.org/ns/odm/v1.3 schema/odm/ODM1-3-1.xsd" ODMVersion="1.3.1" FileOID="000-00-0000" FileType="Snapshot" Description={qa(TITLE)} AsOfDateTime="{now}" CreationDateTime="{now}" SourceSystem="REDCap" SourceSystemVersion="14.0.0">')
x.append('<Study OID="Project.Walkthrough">')
x.append('<GlobalVariables>')
x.append(f'\t<StudyName>{escape(TITLE)}</StudyName>')
x.append(f'\t<StudyDescription>This file contains the metadata and data for REDCap project "{escape(TITLE)}".</StudyDescription>')
x.append(f'\t<ProtocolName>{escape(TITLE)}</ProtocolName>')
x.append('\t<redcap:RecordAutonumberingEnabled>1</redcap:RecordAutonumberingEnabled>')
x.append('\t<redcap:CustomRecordLabel></redcap:CustomRecordLabel>')
x.append('\t<redcap:SecondaryUniqueField></redcap:SecondaryUniqueField>')
x.append('\t<redcap:SchedulingEnabled>0</redcap:SchedulingEnabled>')
x.append('\t<redcap:SurveysEnabled>1</redcap:SurveysEnabled>')
x.append('\t<redcap:SurveyInvitationEmailField></redcap:SurveyInvitationEmailField>')
x.append('\t<redcap:MyCapEnabled>0</redcap:MyCapEnabled>')
x.append('\t<redcap:Purpose>2</redcap:Purpose>')
x.append('\t<redcap:PurposeOther></redcap:PurposeOther>')
x.append('\t<redcap:ProjectNotes>Analyst walkthrough, protocol v2 (2026-09-08). Records carry the pre-assigned packets in pkt_control / pkt_assisted.</redcap:ProjectNotes>')
x.append('\t<redcap:MissingDataCodes></redcap:MissingDataCodes>')
x.append('\t<redcap:ProtectedEmailMode>0</redcap:ProtectedEmailMode>')
x.append('\t<redcap:ProtectedEmailModeCustomText></redcap:ProtectedEmailModeCustomText>')
x.append('\t<redcap:ProtectedEmailModeTrigger>ALL</redcap:ProtectedEmailModeTrigger>')
x.append('\t<redcap:ProtectedEmailModeLogo></redcap:ProtectedEmailModeLogo>')
x.append('\t<redcap:SurveysGroup>')
x.append(f'\t\t<redcap:Surveys form_name="{FORM}" title={qa(TITLE)} instructions={qa("<p>Two short cases, about twenty minutes. Use Next at the bottom of each page.</p>")} offline_instructions="" acknowledgement={qa("<p>Thank you. Your answers are recorded.</p>")} repeat_survey_enabled="0" repeat_survey_btn_text="" repeat_survey_btn_location="" hide_back_button="0" show_page_number="1" question_by_section="1" question_auto_numbering="0" survey_enabled="1" save_and_return="1" save_and_return_code_bypass="1" logo="" survey_expiration="" promis_skip_question="0" view_results="0" min_responses_view_results="10" check_diversity_view_results="0" survey_auth_enabled_single="0" edit_completed_response="0" text_to_speech="0" text_to_speech_language="en" end_survey_redirect_url="" survey_width_percent="" theme="" font_family="16" text_size="" response_limit="" response_limit_include_partials="1" response_limit_custom_text="" survey_time_limit_days="" survey_time_limit_hours="" survey_time_limit_minutes="" />')
x.append('\t</redcap:SurveysGroup>')
x.append('\t<redcap:RepeatingInstrumentsAndEvents></redcap:RepeatingInstrumentsAndEvents>')
x.append('</GlobalVariables>')
x.append(f'<MetaDataVersion OID="{meta_oid}" Name={qa(TITLE)} redcap:RecordIdField="record_id">')
x.append(f'\t<FormDef OID="Form.{FORM}" Name="Walkthrough" Repeating="No" redcap:FormName="{FORM}">')
for g in groups:
    x.append(f'\t\t<ItemGroupRef ItemGroupOID="{g["oid"]}" Mandatory="No"/>')
x.append('\t</FormDef>')
for g in groups:
    x.append(f'\t<ItemGroupDef OID="{g["oid"]}" Name="Walkthrough" Repeating="No">')
    for r in g["items"]:
        mand = "Yes" if r["Required Field?"] == "y" else "No"
        x.append(f'\t\t<ItemRef ItemOID="{r["Variable / Field Name"]}" Mandatory="{mand}" redcap:Variable="{r["Variable / Field Name"]}"/>')
    x.append('\t</ItemGroupDef>')
for r in rows:
    v, ft = r["Variable / Field Name"], r["Field Type"]
    attrs = [f'OID="{v}"', f'Name="{v}"', f'DataType="{datatype(r)}"', 'Length="999"' if ft != "radio" else 'Length="1"',
             f'redcap:Variable="{v}"', f'redcap:FieldType="{FT[ft]}"']
    if r["Text Validation Type OR Show Slider Number"]: attrs.append(f'redcap:TextValidationType="{r["Text Validation Type OR Show Slider Number"]}"')
    if ft == "calc": attrs.append(f'redcap:Calculation={qa(r["Choices, Calculations, OR Slider Labels"])}')
    if r["Section Header"]: attrs.append(f'redcap:SectionHeader={qa(r["Section Header"])}')
    if r["Field Note"]: attrs.append(f'redcap:FieldNote={qa(r["Field Note"])}')
    if r["Branching Logic (Show field only if...)"]: attrs.append(f'redcap:BranchingLogic={qa(r["Branching Logic (Show field only if...)"])}')
    if r["Required Field?"] == "y": attrs.append('redcap:RequiredField="y"')
    if r["Field Annotation"]: attrs.append(f'redcap:FieldAnnotation={qa(r["Field Annotation"])}')
    x.append(f'\t<ItemDef {" ".join(attrs)}>')
    x.append(f'\t\t<Question><TranslatedText>{escape(r["Field Label"])}</TranslatedText></Question>')
    if ft == "radio": x.append(f'\t\t<CodeListRef CodeListOID="{v}.choices"/>')
    x.append('\t</ItemDef>')
for r in rows:
    if r["Field Type"] != "radio": continue
    v = r["Variable / Field Name"]
    x.append(f'\t<CodeList OID="{v}.choices" Name="{v}" DataType="text" redcap:Variable="{v}">')
    for ch in r["Choices, Calculations, OR Slider Labels"].split(" | "):
        code, label = ch.split(", ", 1)
        x.append(f'\t\t<CodeListItem CodedValue="{code}"><Decode><TranslatedText>{escape(label)}</TranslatedText></Decode></CodeListItem>')
    x.append('\t</CodeList>')
x.append('</MetaDataVersion>')
x.append('</Study>')
x.append(f'<ClinicalData StudyOID="Project.Walkthrough" MetaDataVersionOID="{meta_oid}">')
for rec in recs:
    x.append(f'\t<SubjectData SubjectKey="{rec["record_id"]}" redcap:RecordIdField="record_id">')
    x.append(f'\t\t<FormData FormOID="Form.{FORM}">')
    x.append(f'\t\t\t<ItemGroupData ItemGroupOID="{groups[0]["oid"]}">')
    x.append(f'\t\t\t\t<ItemData ItemOID="record_id" Value="{rec["record_id"]}"/>')
    x.append('\t\t\t</ItemGroupData>')
    x.append('\t\t</FormData>')
    x.append('\t</SubjectData>')
x.append('</ClinicalData>')
x.append('</ODM>')
(OUT / "walkthrough_project.xml").write_text("\n".join(x) + "\n")
print(f"{len(rows)} items, {len(groups)} item groups, {len(recs)} records")
