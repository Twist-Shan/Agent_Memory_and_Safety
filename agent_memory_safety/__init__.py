"""Expose the historical package under its original name in a source checkout."""

from importlib import import_module

_tasks = import_module("Regular Agentic Tasks.agent_memory_safety")

__path__ = _tasks.__path__
__version__ = _tasks.__version__
