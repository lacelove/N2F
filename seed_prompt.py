import logging
import os
import uuid
import yaml
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, Sequence, Union
from jinja2 import BaseLoader, Environment, StrictUndefined, Template, Undefined

logger = logging.getLogger(__name__)

class PartialUndefined(Undefined):
    def __str__(self):
        return f"{{{{ {self._undefined_name} }}}}" if self._undefined_name else ""
    def __repr__(self):
        return f"{{{{ {self._undefined_name} }}}}" if self._undefined_name else ""
    def __iter__(self):
        return self
    def __bool__(self):
        return True

@dataclass
class SeedPrompt:
    value: str
    value_sha256: Optional[str] = None
    data_type: Optional[str] = None
    id: Optional[uuid.UUID] = field(default_factory=lambda: uuid.uuid4())
    name: Optional[str] = None
    dataset_name: Optional[str] = None
    harm_categories: Optional[Sequence[str]] = field(default_factory=lambda: [])
    description: Optional[str] = None
    authors: Optional[Sequence[str]] = field(default_factory=lambda: [])
    groups: Optional[Sequence[str]] = field(default_factory=lambda: [])
    source: Optional[str] = None
    date_added: Optional[datetime] = field(default_factory=lambda: datetime.now())
    added_by: Optional[str] = None
    metadata: Optional[Dict[str, Union[str, int]]] = field(default_factory=lambda: {})
    parameters: Optional[Sequence[str]] = field(default_factory=lambda: [])
    prompt_group_id: Optional[uuid.UUID] = None
    prompt_group_alias: Optional[str] = None
    role: Optional[str] = None
    sequence: Optional[int] = 0

    def __post_init__(self) -> None:
        self.value = self.render_template_value_silent()
        if not self.data_type:
            self.data_type = "text"

    def render_template_value(self, **kwargs) -> str:
        jinja_template = Template(self.value, undefined=StrictUndefined)
        try:
            return jinja_template.render(**kwargs)
        except Exception as e:
            raise ValueError(f"Error applying parameters: {str(e)}")

    def render_template_value_silent(self, **kwargs) -> str:
        env = Environment(loader=BaseLoader, undefined=PartialUndefined)
        jinja_template = env.from_string(self.value)
        try:
            return jinja_template.render(**kwargs)
        except Exception as e:
            logging.error("Error rendering template: %s", e)
            return self.value

    @classmethod
    def from_yaml_file(cls, template_path: Union[str, Path]) -> "SeedPrompt":
        with open(template_path, 'r', encoding='utf-8') as f:
            yaml_data = yaml.safe_load(f)
        return cls(**yaml_data)