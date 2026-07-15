"""
Cancer-Tailored ADC Design Engine — orchestrator
=================================================
Runs the five modules as Claude Science sub-agents in three dependency-ordered
waves, given an (indication, failed_drug) pair. Each module queries live public
databases through MCP connectors and returns a structured result plus artifacts.

This file documents the orchestration. It is designed to run inside a Claude
Science session, where `host.delegate` spawns sub-agents and `host.mcp` reaches
the connectors. The module TASK prompts and OUTPUT_SCHEMAs live in src/modules/.

    Wave 1 (parallel):  A Resistance decode  +  B Target selection
    Wave 2 (parallel):  C Payload/linker/DAR +  D Structural assembly
    Wave 3:             E Landscape & dossier

Waves are sequential because each wave's prompt is seeded with the previous
wave's findings (e.g. Module C is told the payload MoA Module A said to avoid).
"""
from modules import (
    module_a_resistance as A,
    module_b_target as B,
    module_c_payload as C,
    module_d_structure as D,
    module_e_landscape as E,
)


def _fill(task, **ctx):
    """Fill a module TASK template with the case context."""
    return task.format(**ctx)


def run(host, indication, failed_drug):
    """
    Execute the engine end-to-end. `host` is the Claude Science host object
    (provides host.delegate). Returns the five module results.
    """
    ctx = {"indication": indication, "failed_drug": failed_drug}

    # --- Wave 1: resistance decode + target selection (independent) ---
    wave1 = host.delegate([
        {"name": "Resistance decode",
         "task": _fill(A.TASK, **ctx), "output_schema": A.OUTPUT_SCHEMA,
         "context_summary": f"ADC engine. Case: {indication} refractory to {failed_drug}."},
        {"name": "Target selection",
         "task": _fill(B.TASK, **ctx), "output_schema": B.OUTPUT_SCHEMA,
         "context_summary": f"ADC engine. Case: {indication} refractory to {failed_drug}."},
    ])
    resistance, targets = wave1[0], wave1[1]

    # --- Wave 2: payload/linker + structure (seeded with wave-1 findings) ---
    seed = (f"Module A payload_moa_to_avoid: {resistance['structured_output'].get('payload_moa_to_avoid')}. "
            f"Module B top target: {targets['structured_output'].get('top_recommendation')}.")
    wave2 = host.delegate([
        {"name": "Payload & linker",
         "task": _fill(C.TASK, **ctx), "output_schema": C.OUTPUT_SCHEMA,
         "context_summary": "ADC engine. " + seed},
        {"name": "Structure assembly",
         "task": _fill(D.TASK, **ctx), "output_schema": D.OUTPUT_SCHEMA,
         "context_summary": "ADC engine. " + seed},
    ])
    payload, structure = wave2[0], wave2[1]

    # --- Wave 3: landscape (seeded with the full design) ---
    landscape = host.delegate({
        "name": "Landscape & dossier",
        "task": _fill(E.TASK, **ctx), "output_schema": E.OUTPUT_SCHEMA,
        "context_summary": "ADC engine. " + seed +
        f" Payload: {payload['structured_output'].get('primary_payload')}.",
    })

    return {
        "resistance": resistance, "targets": targets, "payload": payload,
        "structure": structure, "landscape": landscape,
    }


if __name__ == "__main__":
    # In a Claude Science session `host` is injected; this is the entry point.
    #   from engine import run
    #   results = run(host, "triple-negative breast cancer",
    #                       "datopotamab deruxtecan (Dato-DXd)")
    # The venetoclax-resistant AML case named at project start runs identically:
    #   results = run(host, "acute myeloid leukemia", "venetoclax")
    raise SystemExit("Run inside a Claude Science session with `host` injected. "
                     "See README for the two worked cases.")
