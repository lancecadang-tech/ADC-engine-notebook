"""
Boltz-2 folding via NVIDIA BioNeMo NIM
======================================
This is the exact code used in Module D to (a) co-fold an antibody Fab with an
antigen ectodomain and (b) fold candidate antigen ectodomains single-sequence,
against the hosted Boltz-2 NIM at health.api.nvidia.com.

In Claude Science this runs inside a `compute_provider` inference cell scoped to
a registered endpoint, where BASE_URL and the API key are injected into the
kernel environment. Registration (once):

    endpoint name : boltz2-service
    url           : https://health.api.nvidia.com/v1/biology/mit/boltz2
    credential    : NVIDIA_API_KEY  (hosted / remote mode)

The function below is transport-agnostic — pass base_url + key and it works from
any environment with network access to the NIM.
"""
import os
import json
import httpx


def fold(sequences, base_url=None, api_key=None,
         recycling_steps=3, sampling_steps=50, diffusion_samples=1,
         step_scale=1.638, timeout=900):
    """
    Fold one complex with Boltz-2.

    sequences : list of (chain_id, sequence) tuples. One entry => monomer fold;
                multiple entries => complex co-fold (e.g. Fab VH, VL + antigen).
    Returns the parsed NIM response: structures[], and confidence metrics
    (ptm_scores, iptm_scores, complex_plddt_scores, confidence_scores).
    """
    base_url = base_url or os.environ["BASE_URL"]
    api_key = api_key or os.environ.get("INFER_API_KEY") or os.environ.get("NVIDIA_API_KEY")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    body = {
        "polymers": [
            {"id": cid, "molecule_type": "protein", "sequence": seq}
            for cid, seq in sequences
        ],
        "recycling_steps": recycling_steps,
        "sampling_steps": sampling_steps,
        "diffusion_samples": diffusion_samples,
        "step_scale": step_scale,
        "without_potentials": False,
    }
    url = base_url.rstrip("/") + "/predict"
    with httpx.Client(timeout=timeout) as cli:
        r = cli.post(url, headers=headers, json=body)
    r.raise_for_status()
    return r.json()


def save_structure(result, out_path, index=0):
    """Write the predicted mmCIF (result['structures'][index]) to out_path."""
    cif = result["structures"][index]["structure"]
    with open(out_path, "w") as f:
        f.write(cif)
    return out_path


def summarize(result):
    """Extract the headline confidence metrics."""
    def first(key):
        v = result.get(key)
        return v[0] if isinstance(v, list) and v else None
    return {
        "ptm": first("ptm_scores"),
        "iptm": first("iptm_scores"),
        "complex_plddt": first("complex_plddt_scores"),
        "confidence": first("confidence_scores"),
    }


if __name__ == "__main__":
    # Example: fold the LIV-1 (ZIP6, UniProt Q13433) ectodomain, residues 29-325.
    LIV1_ECTO = (
        "FPQTTEKISPNWESGINVDLAISTRQYHLQQLFYRYGENNSLSVEGFRKLLQNIGIDKIKRIHIHHDHDH"
        "HSDHEHHSDHERHSDHEHHSEHEHHSDHDHHSHHNHAASGKNKRKALCPDHDSDSSGKDPRNSQGKGAHR"
        "PEHASGRRNVKDSVSASEVTSTVYNTVSEGTHFLETIETPRPGKLFPKDVSSSTPPSVTSKSRVSRLAGR"
        "KTNESVSEPRKGFMYSRNTNENPQECFNASKLLTSHGMGIQVPLNATEFNYLCPAIINQIDARSCLIHTS"
        "EKKAEIPPKTYSLQIAW"
    )
    res = fold([("A", LIV1_ECTO)])
    print(json.dumps(summarize(res), indent=2))
    save_structure(res, "boltz2_liv1_ectodomain_fold.cif")
