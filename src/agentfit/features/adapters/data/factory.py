"""Factory returning the default stack adapter registry."""

from agentfit.features.adapters.data.gradle import GradleAdapter
from agentfit.features.adapters.data.npm import NpmAdapter
from agentfit.features.adapters.data.python_pytest import PythonPytestAdapter
from agentfit.features.adapters.domain.registry import AdapterRegistry


def default_adapter_registry() -> AdapterRegistry:
    """Build the default registry ordered by stack specificity."""
    return AdapterRegistry(
        [
            GradleAdapter(),
            NpmAdapter(),
            PythonPytestAdapter(),
        ]
    )
