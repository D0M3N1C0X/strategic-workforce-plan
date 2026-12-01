"""
workforce-cost-model's settings and employer-cost rules, loaded from the copies in data/source after checking their
checksums. The two projects both have a module called config, so the copies are loaded under their own names.
"""
import hashlib
import importlib.util
import sys
import types

import config as C


def _verify() -> None:
    for path, digest in C.WCM_FILES.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit(f"{path} does not match the pinned checksum; copy it again from {C.WCM_REPO} at "
                             f"{C.WCM_COMMIT}")


def _load() -> tuple[types.ModuleType, types.ModuleType]:
    _verify()
    paths = list(C.WCM_FILES)
    spec = importlib.util.spec_from_loader("wcm_config", loader=None)
    cfg = importlib.util.module_from_spec(spec)
    cfg.__file__ = str(paths[0])                     # its paths point inside data/; none of them is read here
    exec(compile(paths[0].read_text(encoding="utf-8"), str(paths[0]), "exec"), cfg.__dict__)
    cost = types.ModuleType("wcm_employer_cost")
    source = paths[1].read_text(encoding="utf-8").replace("import config as C", "")
    cost.__dict__["C"] = cfg
    exec(compile(source, str(paths[1]), "exec"), cost.__dict__)
    sys.modules.setdefault("wcm_config", cfg)
    return cfg, cost


CONFIG, COST = _load()


def loaded(country: str, base: float, level: str) -> float:
    """The fully loaded annual cost of one person: base pay plus the level's target bonus, plus every employer
    on-cost with workforce-cost-model's rules (TFR on base pay in Italy)."""
    gross = base * (1 + CONFIG.BONUS_TARGET[level])
    return COST.total(country, gross, base)
