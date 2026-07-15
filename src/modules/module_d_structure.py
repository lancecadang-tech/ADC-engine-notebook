"""
Module D — Structural Assembly
==============================
Retrieve real antibody/antigen structures, fold candidate antigen ectodomains,
and specify the co-folding + inverse-design protocol. The folding is executed
with Boltz-2 (NVIDIA BioNeMo NIM) — see src/folding/boltz2_fold.py.

The structural axis is a SECOND scoring dimension that the expression ranking
(Module B) cannot capture: an antigen that scores well on expression/safety may
have a poorly-folded, disordered ectodomain that offers no confident epitope.
In the TNBC/Dato-DXd run this inverted the ranking (B7-H3 pLDDT 91 vs LIV-1 33).

Data sources: RCSB PDB, AlphaFold, UniProt; Boltz-2 for prediction.
"""

TASK = r"""
You are Module D (Structural Assembly) of an ADC design engine.
CASE: {indication} refractory to {failed_drug}. New target antigen + backups
from Module B.

GOAL: Retrieve real structures needed to assemble/validate an antibody-antigen
complex, and lay out the co-folding + inverse-design protocol with the exact
input FASTA sequences so folding can run immediately.

Use host.mcp(server, method, **kwargs):
- mcp-structures-interactions: pdb_search_structures, pdb_get_structure,
  alphafold_get_prediction, alphafold_check_coverage
- mcp-genes-ontologies / mcp-protein-annotation: UniProt sequence + topology for
  the antigen ECTODOMAIN (the ADC binds the extracellular region only)
- mcp-pubmed: published antibody structures against these targets

TASKS:
1. For the primary antigen: UniProt sequence + membrane topology; identify the
   EXTRACELLULAR DOMAIN residue ranges; get the AlphaFold model; extract the
   ectodomain FASTA.
2. For backups: check PDB for existing structures and antibody-bound complexes.
3. Antibody scaffold: identify a suitable Fab/IgG framework; if no antibody
   exists for the target, specify a humanized IgG1 framework template.
4. Write the FOLDING + DESIGN PROTOCOL naming the tools:
   - Antigen ectodomain fold: AlphaFold2 / ESMFold2 / Boltz-2
   - Antibody-antigen complex: co-fold (Boltz-2 / Chai-1)
   - Interface redesign: ProteinMPNN (hold epitope fixed), validate by re-fold
   - State which step needs GPU/NIM.
5. WRITE OUT the actual FASTA sequences as artifacts.

Save structure_plan.json, structure_plan.md, and FASTA/structure files.
INCLUDE the antigen ectodomain sequence as a string in the output.
"""

OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "antigen": {"type": "string"},
        "antigen_uniprot": {"type": "string"},
        "ectodomain_ranges": {"type": "string"},
        "antigen_ectodomain_sequence": {"type": "string"},
        "alphafold_model": {"type": "string"},
        "retrieved_pdb_ids": {"type": "array", "items": {"type": "string"}},
        "antibody_scaffold": {"type": "string"},
        "folding_protocol": {"type": "array", "items": {"type": "string"}},
        "gpu_steps": {"type": "array", "items": {"type": "string"}},
        "artifacts": {"type": "array", "items": {"type": "string"}},
    },
}
