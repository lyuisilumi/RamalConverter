from dataclasses import dataclass, field
from typing import Dict, Any


@dataclass
class ConversionModel:
    """Representa um modelo de conversão salvo em JSON."""
    name: str
    mappings: Dict[str, Any] = field(default_factory=dict)
    prefix: str = ""
    suffix: str = ""
    fixed_values: Dict[str, Any] = field(default_factory=dict)
    mode: str = "custom"
