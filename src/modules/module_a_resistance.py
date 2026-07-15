"""
Module A — Resistance Decode
============================
Given (indication, failed_drug), establish the failed drug's composition and
classify the resistance mechanisms, so downstream modules know which payload
mechanism-of-action (MoA) and which target antigen to AVOID.

This is a Claude Science agent module: it runs as a sub-agent that queries live
public databases through MCP connectors. The TASK string below is the exact
prompt the sub-agent receives; OUTPUT_SCHEMA is the structured result it must
return. Data sources: ChEMBL, Drugs@FDA, PubMed, bioRxiv, OpenAlex, cBioPortal,
Open Targets.

The engine does not hardcode answers — every drug ID, mechanism, and citation
is retrieved at run time and cited by identifier.
"""

TASK = r"""
You are Module A (Resistance Decode) of an ADC design engine.
CASE: {indication} that has PROGRESSED on {failed_drug}.

GOAL: Establish what {failed_drug} is, and classify the resistance mechanisms so
downstream modules know which payload mechanism-of-action (MoA) and which target
antigen to AVOID.

Use the connected MCP servers via host.mcp(server, method, **kwargs).
Relevant servers: mcp-chembl (drug_search, get_mechanism, get_admet),
mcp-drug-regulatory (Drugs@FDA / SPL labels), mcp-pubmed, mcp-biorxiv,
mcp-literature (OpenAlex), mcp-cancer-models (cBioPortal),
mcp-clinical-genomics (Open Targets).

TASKS:
1. Confirm the failed drug's composition: antibody target, payload, linker,
   drug-to-antibody ratio. Pull mechanism/potency from ChEMBL/PubChem.
2. Establish the payload MoA that must be avoided, and note cross-resistance
   implications for OTHER ADCs sharing that payload class.
3. Search literature for documented resistance mechanisms, and bucket them into:
   - Antigen-level (downregulation / loss / heterogeneity / mislocalization)
   - Payload-level / DNA-damage response (e.g. SLFN11, target mutation, DDR)
   - Efflux / MDR (ABCG2/BCRP, ABCB1/P-gp)
   - Linker / trafficking (internalization, lysosomal function, payload release)
   - Signaling bypass / apoptosis evasion
4. For each bucket give: mechanism, evidence strength (from citations actually
   retrieved), and the DESIGN IMPLICATION (what design lever neutralizes it).
5. Verdict: which payload MoA classes are ORTHOGONAL (safe) vs CROSS-RESISTANT
   (avoid), and whether the incumbent antigen should be abandoned.

Cite real PMIDs/DOIs you retrieve — do not fabricate.
Save resistance_decode.json and resistance_decode.md as artifacts.
"""

OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "dato_dxd_composition": {"type": "object", "properties": {
            "antibody_target": {"type": "string"},
            "payload": {"type": "string"},
            "payload_moa": {"type": "string"},
            "linker": {"type": "string"},
        }},
        "payload_moa_to_avoid": {"type": "array", "items": {"type": "string"}},
        "cross_resistant_adcs": {"type": "array", "items": {"type": "string"}},
        "resistance_buckets": {"type": "array", "items": {"type": "object", "properties": {
            "bucket": {"type": "string"},
            "mechanism": {"type": "string"},
            "evidence": {"type": "string"},
            "design_implication": {"type": "string"},
            "citations": {"type": "array", "items": {"type": "string"}},
        }}},
        "orthogonal_payload_classes": {"type": "array", "items": {"type": "string"}},
        "abandon_trop2": {"type": "string"},
        "artifacts": {"type": "array", "items": {"type": "string"}},
    },
}
