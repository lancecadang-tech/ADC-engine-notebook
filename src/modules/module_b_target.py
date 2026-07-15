"""
Module B — Target Selection
===========================
Enumerate candidate cell-surface antigens and rank them by (a) tumor
prevalence/expression AND (b) NORMAL-TISSUE SAFETY WINDOW (on-target/off-tumor
toxicity risk). The distinguishing feature of the engine: a target is not just
"high in tumor" but "high in tumor AND low in the normal tissue whose damage
would be dose-limiting" — the GTEx + Human Protein Atlas cross-check.

Data sources: Open Targets, cBioPortal, GTEx (normal tissue), Human Protein
Atlas, UniProt (membrane topology).
"""

TASK = r"""
You are Module B (Target Selection) of an ADC design engine.
CASE: {indication} that has progressed on {failed_drug}. We need ALTERNATIVE
cell-surface antigen targets for a new ADC.

GOAL: Enumerate candidate surface antigens and rank them by tumor prevalence AND
normal-tissue safety window. The winner should be a validated, membrane-localized
ADC target with high tumor expression and low expression in critical normal
tissues.

Use host.mcp(server, method, **kwargs). Servers:
- mcp-clinical-genomics: Open Targets (target-disease association & tractability)
- mcp-cancer-models: cBioPortal cohorts
- mcp-expression: GTEx normal-tissue expression  <-- the critical safety filter
- mcp-protein-annotation: Human Protein Atlas (normal + cancer, subcellular loc)
- mcp-genes-ontologies: UniProt (membrane topology; must be a plasma-membrane
  protein with an extracellular domain)

FOR EACH candidate:
1. Confirm plasma-membrane localization + extracellular domain.
2. Tumor / indication expression prevalence.
3. NORMAL tissue expression across critical organs (heart, lung, liver, kidney,
   GI, brain, marrow/blood, skin) — identify any high-expression normal tissue
   that creates a toxicity liability.
4. Compute a qualitative SAFETY WINDOW (tumor-high/normal-low = wide;
   tumor-high/normal-also-high = narrow) and the dose-limiting-toxicity organ.
5. Note whether an ADC against this target already exists.

Produce a RANKED table. Down-rank the incumbent antigen given antigen-loss risk
in the refractory setting. Cite real data sources.
Save target_ranking.json and target_ranking.md as artifacts.
"""

OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "ranked_targets": {"type": "array", "items": {"type": "object", "properties": {
            "rank": {"type": "integer"},
            "gene": {"type": "string"},
            "protein": {"type": "string"},
            "membrane_confirmed": {"type": "boolean"},
            "tnbc_expression": {"type": "string"},
            "normal_tissue_risk": {"type": "string"},
            "safety_window": {"type": "string"},
            "existing_adc": {"type": "string"},
            "overall_score": {"type": "string"},
        }}},
        "top_recommendation": {"type": "string"},
        "rationale": {"type": "string"},
        "artifacts": {"type": "array", "items": {"type": "string"}},
    },
}
