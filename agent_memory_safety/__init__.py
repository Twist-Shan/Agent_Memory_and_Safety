"""Expose the historical package under its original name in a source checkout."""

from Legacy import agent_memory_safety as _legacy

__path__ = _legacy.__path__
__version__ = _legacy.__version__
