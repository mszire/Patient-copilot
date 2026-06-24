from __future__ import annotations

from pathlib import Path

import yaml

from app.config import Settings
from app.models.schemas import ProtocolDefinition


class ProtocolLoader:
    def __init__(self, settings: Settings):
        self._protocol_dir = Path(settings.protocol_dir)
        self._cache: dict[str, ProtocolDefinition] = {}

    def load_protocol(self, protocol_id: str) -> ProtocolDefinition:
        if protocol_id in self._cache:
            return self._cache[protocol_id]
        path = self._protocol_dir / f"{protocol_id}.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        protocol = ProtocolDefinition.model_validate(data)
        self._cache[protocol_id] = protocol
        return protocol

    def all_protocols(self) -> list[ProtocolDefinition]:
        protocols: list[ProtocolDefinition] = []
        for path in sorted(self._protocol_dir.glob("*.yaml")):
            protocols.append(self.load_protocol(path.stem))
        return protocols
