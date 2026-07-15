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

## Source code

The engine is a Claude Science agent workflow: an orchestrator spawns five
module sub-agents, each of which queries live public databases through MCP
connectors and returns a structured result. The source captures the module
definitions (the exact task prompts + output schemas), the real Boltz-2 folding
client, and the figure-generation code.

```
src/
  engine.py                  orchestrator — runs the 5 modules in 3 waves
  modules/
    module_a_resistance.py   A · resistance decode  (task + output schema)
    module_b_target.py       B · target selection
    module_c_payload.py      C · payload / linker / DAR
    module_d_structure.py    D · structural assembly
    module_e_landscape.py    E · competitive & regulatory landscape
  folding/
    boltz2_fold.py           Boltz-2 client (NVIDIA BioNeMo NIM) — the code
                             that actually folded the ectodomains & complex
  figures/
    make_figures.py          regenerates the data-driven figures from data/
data/
  *.json                     the five modules' structured outputs (live-sourced)
  structures/*.cif           Boltz-2 predicted structures
docs/
  research_narrative.md      how the candidate was generated (human-in-the-loop)
index.html                   the interactive dossier (GitHub Pages)
```

**Reproduce the pieces that run standalone:**

```bash
pip install -r requirements.txt
python src/figures/make_figures.py          # regenerate Fig 3 & Fig 8 from data/
python src/folding/boltz2_fold.py           # fold LIV-1 ectodomain (needs a
                                            # Boltz-2 endpoint + NVIDIA_API_KEY)
```

The orchestrator (`src/engine.py`) runs inside a Claude Science session, where
the `host` object and MCP connectors are provided. The same pipeline runs the
venetoclax-resistant AML case named at project start by changing one line:
`run(host, "acute myeloid leukemia", "venetoclax")`.

## How the candidate was generated

`docs/research_narrative.md` is a human-in-the-loop provenance account: the five
reasoning decisions (each tied to a data query and a branch point), the four
points where a human steered the trajectory, and — recorded honestly — the two
places the automation erred and how they were caught.

---
*In-silico design hypothesis, not an experimentally validated asset. Not medical advice.*
