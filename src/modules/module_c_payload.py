"""
Module C — Payload + Linker + DAR
=================================
Choose a payload mechanistically ORTHOGONAL to the resistance decoded by Module
A, and ideally a POOR substrate for P-gp/BCRP efflux. Then match a linker
chemistry and drug-to-antibody ratio (DAR).

Key engine insight: SLFN11/DNA-damage-response resistance is engaged
specifically by replication-blocking DNA damage; payloads that cause no DNA
damage (tubulin inhibitors, RNA-pol-II inhibitors) are therefore indifferent to
SLFN11 status. Among auristatins, MMAF (charged, poor P-gp substrate) beats MMAE
(P-gp substrate) when efflux is a resistance driver.

Data sources: ChEMBL, PubChem, ZINC, PubMed.
"""

TASK = r"""
You are Module C (Payload + Linker + DAR) of an ADC design engine.
CASE: {indication} refractory to {failed_drug}.

CONSTRAINT from Module A: the new payload MUST be mechanistically ORTHOGONAL to
the failed drug's payload MoA (payload_moa_to_avoid), and ideally a POOR substrate
for P-gp/BCRP efflux. Do not duplicate cross_resistant_adcs.

TARGET context from Module B: top-ranked antigen and any existing ADC against it
(favour DIFFERENTIATION over rebuilding a known asset).

Use host.mcp(server, method, **kwargs): mcp-chembl, mcp-chemistry (PubChem),
mcp-zinc, mcp-pubmed, mcp-literature.

TASKS:
1. Enumerate orthogonal payload CLASSES (mechanism, representative warheads,
   clinical-ADC precedent): auristatins (MMAE/MMAF), maytansinoids (DM1/DM4),
   PBD/duocarmycin/IGN DNA crosslinkers, alpha-amanitin (RNA-pol-II), others.
2. For each: potency, mechanism (ChEMBL get_mechanism), physchem/SMILES
   (PubChem), and P-gp/BCRP efflux-substrate status.
3. Score each class on ORTHOGONALITY (mechanism + efflux + SLFN11 independence).
4. Recommend a PRIMARY payload + BACKUP, tying back to the resistance buckets.
5. LINKER: cleavable vs non-cleavable matched to payload, internalization,
   bystander need.
6. DAR: recommend a value with justification (potency/antigen-density/PK).
7. Final PAYLOAD + LINKER + DAR as a coherent design, with SMILES.

Cite real ChEMBL IDs, PubChem CIDs, PMIDs.
Save payload_linker_dar.json and payload_linker_dar.md as artifacts.
"""

OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "payload_classes_evaluated": {"type": "array", "items": {"type": "object", "properties": {
            "class": {"type": "string"},
            "mechanism": {"type": "string"},
            "representative_warheads": {"type": "array", "items": {"type": "string"}},
            "slfn11_independent": {"type": "boolean"},
            "efflux_substrate": {"type": "string"},
            "orthogonality_score": {"type": "string"},
            "clinical_precedent": {"type": "string"},
        }}},
        "primary_payload": {"type": "string"},
        "primary_payload_smiles": {"type": "string"},
        "backup_payload": {"type": "string"},
        "linker_recommendation": {"type": "string"},
        "dar_recommendation": {"type": "string"},
        "design_rationale": {"type": "string"},
        "artifacts": {"type": "array", "items": {"type": "string"}},
    },
}
