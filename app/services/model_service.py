import json
from app.models.model import ConversionModel
from typing import Dict


class ModelService:
    def save(self, model: ConversionModel, path: str):
        payload = {
            'name': model.name,
            'mappings': model.mappings,
            'prefix': model.prefix,
            'suffix': model.suffix,
            'fixed_values': model.fixed_values,
            'mode': model.mode,
        }
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

    def load(self, path: str) -> ConversionModel:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return ConversionModel(
            name=data.get('name', ''),
            mappings=data.get('mappings', {}),
            prefix=data.get('prefix', ''),
            suffix=data.get('suffix', ''),
            fixed_values=data.get('fixed_values', {}),
            mode=data.get('mode', 'custom'),
        )
