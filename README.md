# Cancer-Tailored ADC Design Engine

An AI agent that reads *why* an approved cancer drug failed a tumor — then designs a new antibody–drug conjugate (ADC) engineered to dodge that exact resistance. Built end-to-end in **Claude Science** for the Claude Life Sciences Hackathon (Research Track).

**By Lance Cadang with Claude Science.**

## The design dossier
📄 **[View the full interactive dossier →](https://lancecadang-tech.github.io/ADC-engine-notebook/)**
*(8 figures, 4 tables, live-sourced identifiers — opens as a standalone web page)*

## What it does
One agent, five modules, each querying live public databases — not memorized answers. Test case: triple-negative breast cancer that progressed on datopotamab deruxtecan (Dato-DXd).

| Module | Question | Data sources |
|---|---|---|
| A · Resistance decode | Why did the last drug fail? | ChEMBL · Drugs@FDA · PubMed |
| B · Target selection | Which antigen is safe and tumor-specific? | Open Targets · GTEx · HPA · UniProt |
| C · Payload / linker / DAR | Which warhead is orthogonal to the resistance? | PubChem · ChEMBL |
| D · Structural assembly | Do the structures support the design? | RCSB PDB · AlphaFold · Boltz-2 (NVIDIA BioNeMo) |
| E · Landscape & dossier | Is there competitive white space? | ClinicalTrials.gov · bioRxiv |

## Key findings
1. **The failure is payload-class, not the molecule** — Dato-DXd's TOP1-inhibitor warhead is cross-resisted by every TOP1i ADC, so the fix is a new mechanism.
2. **A resistance-orthogonal design** — LIV-1 antigen + MMAF payload (dodges both TOP1i and efflux resistance) + non-cleavable linker, DAR4.
3. **Structure overturned the answer** — Boltz-2 folded all three candidate targets and inverted the expression ranking: the top expression target (LIV-1) is the weakest structure (pLDDT 33); B7-H3 is strongest (91). The output is a two-axis map, not a single pick.

---
*In-silico design hypothesis, not an experimentally validated asset. Not medical advice.*
