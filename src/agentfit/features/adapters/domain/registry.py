"""Registry for discovering and resolving stack adapters by name or repository."""

from collections.abc import Sequence
from pathlib import Path

from agentfit.features.adapters.domain.base import StackAdapter
from agentfit.features.adapters.domain.models import ADAPTER_AUTO, AdapterError


class AdapterRegistry:
    """Ordered collection of stack adapters supporting explicit lookup and auto-detection."""

    def __init__(self, adapters: Sequence[StackAdapter]) -> None:
        self._adapters: tuple[StackAdapter, ...] = tuple(adapters)
        self._by_name: dict[str, StackAdapter] = {
            adapter.name: adapter for adapter in self._adapters
        }

    @property
    def names(self) -> tuple[str, ...]:
        """Registered adapter names in priority order."""
        return tuple(adapter.name for adapter in self._adapters)

    def get(self, name: str) -> StackAdapter:
        """Return the adapter matching `name` or raise AdapterError."""
        normalized = name.strip().lower()
        adapter = self._by_name.get(normalized)
        if adapter is None:
            raise AdapterError(normalized)
        return adapter

    def detect(self, repo: Path) -> StackAdapter | None:
        """Return the first adapter whose `detect(repo)` returns True, or None."""
        for adapter in self._adapters:
            if adapter.detect(repo):
                return adapter
        return None

    def resolve(
        self,
        name: str,
        repo: Path,
        default: str | None = None,
    ) -> StackAdapter | None:
        """Resolve an explicit adapter name or auto-detect from `repo`."""
        normalized = name.strip().lower()
        if normalized != ADAPTER_AUTO:
            return self.get(normalized)
        detected = self.detect(repo)
        if detected is not None:
            return detected
        if default is not None:
            return self.get(default)
        return None
