from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
from types import ModuleType

_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))


def load_mod(rel_path: str, mod_name: str | None = None) -> ModuleType:
    target = _ROOT / rel_path
    name = mod_name or f"_mw_{rel_path.replace('/', '_').removesuffix('.py')}"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, target)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load {target}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module
