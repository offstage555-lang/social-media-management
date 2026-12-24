"""NEED registry (blueprint §21.3, owner clause C-66).

An agent declares what it needs. When something is missing the task is PARKED as NEED (never failed), IG-00 and CUE
are told which setup step fixes it, and the task wakes by itself once the check passes.
"""
import os
from pathlib import Path


def _env(root, acct):
    p = Path(root) / "accounts" / acct / ".env"
    out = {}
    if p.exists():
        for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1); out[k.strip()] = v.strip().strip('"')
    return out


def _renderer():
    if os.environ.get("HIVE_FAKE_RENDER"): return True
    try:
        import importlib.util
        return importlib.util.find_spec("PIL") is not None
    except Exception:
        return False


def _has(root, acct, *keys):
    e = _env(root, acct)
    return all(e.get(k) for k in keys)


NEEDS = {
    # name: (check(root, acct) -> bool, setup step, plain message for CUE)
    "IG_TOKEN": (lambda r, a: _has(r, a, "IG_USER_ID", "IG_ACCESS_TOKEN"), "S04",
                 "Instagram connect nahi hai (token + account ID). Setup step S04: CUE 5 step mein karwayega."),
    "POSTIZ_KEY": (lambda r, a: _has(r, a, "POSTIZ_API_URL", "POSTIZ_API_KEY"), "S06",
                   "Postiz connect nahi hai (D-20). Setup step S06: Postiz mein API key banao aur set_secret.py se daalo (smm.setup_tools karwayega)."),
    "EDITOR_FOLDER": (lambda r, a: bool(_env(r, a).get("EDITOR_FOLDER")) and Path(_env(r, a)["EDITOR_FOLDER"]).exists(), "S10",
                      "Editor ka folder attach nahi hai. Setup step S10: editor environment ka folder do."),
    "BRAND_KIT": (lambda r, a: (Path(r) / "accounts" / a / "brand" / "brand.json").exists(), "S12",
                  "Brand kit nahi hai (rang, font, logo). Setup step S12: CUE aapse logo aur rang poochkar brand.json banayega."),
    "RENDERER": (lambda r, a: _renderer(), "S13",
                 "Design ko image banane wala tool (Pillow) install nahi hai. Chalao: cd 03_Instagram && python3 -m smm.setup_tools --account <a> --only pillow"),
    "INPUT_SHEET": (lambda r, a: _has(r, a, "INPUT_SHEET_URL", "INPUT_SHEET_TOKEN"), "S05",
                    "Input Master sheet judi nahi hai. Setup step S05."),
}


def missing(root, acct, names):
    return [n for n in names if n in NEEDS and not NEEDS[n][0](root, acct)]


def met(root, acct, name):
    return name in NEEDS and NEEDS[name][0](root, acct)


def message(name):
    n = NEEDS.get(name)
    return f"{n[2]} (step {n[1]})" if n else f"{name} missing"
