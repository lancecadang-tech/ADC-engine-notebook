"""
Module E — Competitive & Regulatory Landscape
==============================================
Map the competitive and regulatory landscape so the design can be positioned and
de-risked: approved ADCs and standard-of-care sequence, per-target clinical
competition, payload-class white space, and development risks.

Data sources: ClinicalTrials.gov, Drugs@FDA, ChEMBL, PubMed, bioRxiv.
"""

TASK = r"""
You are Module E (Competitive & Regulatory Landscape) of an ADC design engine.
CASE: {indication} refractory to {failed_drug}. Proposed design: target + payload
+ linker + DAR from Modules B and C.

GOAL: Map the competitive and regulatory landscape.

Use host.mcp(server, method, **kwargs):
- mcp-clinical-trials: ClinicalTrials.gov (trials by target/condition/intervention)
- mcp-drug-regulatory: Drugs@FDA (approved ADCs, applications, dates, labels)
- mcp-chembl: drug/mechanism records
- mcp-pubmed / mcp-literature: recent reviews on the treatment landscape

TASKS:
1. Approved ADCs relevant to the indication (Drugs@FDA): targets, payloads,
   approval dates, application numbers; establish the standard-of-care sequence.
2. Per-target competitive landscape (ClinicalTrials.gov): agents, NCTs, status,
   why any stalled.
3. Payload-class differentiation: articulate the WHITE SPACE for the proposed
   payload class in the post-failure setting.
4. Summarize: competitive intensity per target, regulatory precedent for the
   payload/linker classes, the differentiation thesis, key development risks.

Cite real NCT numbers and FDA application numbers — do not fabricate.
Save landscape.json and landscape.md as artifacts.
"""

OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "approved_adcs_breast": {"type": "array", "items": {"type": "object", "properties": {
            "drug": {"type": "string"}, "target": {"type": "string"},
            "payload": {"type": "string"}, "approval": {"type": "string"},
            "fda_app": {"type": "string"},
        }}},
        "target_competition": {"type": "array", "items": {"type": "object", "properties": {
            "target": {"type": "string"},
            "agents": {"type": "array", "items": {"type": "string"}},
            "ncts": {"type": "array", "items": {"type": "string"}},
            "status_note": {"type": "string"}, "intensity": {"type": "string"},
        }}},
        "white_space_thesis": {"type": "string"},
        "development_risks": {"type": "array", "items": {"type": "string"}},
        "differentiation_summary": {"type": "string"},
        "artifacts": {"type": "array", "items": {"type": "string"}},
    },
}
