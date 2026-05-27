"""
unboxapi_safety_proxy — Interface skeleton for the UnboxAPI safety-proxy layer.

IMPORTANT: This package is a SKELETON INTERFACE ONLY. It provides no
production safety guarantees. See README.md and docs/threat-model.md.
"""

from .interfaces import (
    CallContext,
    HookAction,
    HookResult,
    SafetyHook,
    SafetyProxy,
)

__all__ = [
    "CallContext",
    "HookAction",
    "HookResult",
    "SafetyHook",
    "SafetyProxy",
]

__version__ = "0.1.0"
