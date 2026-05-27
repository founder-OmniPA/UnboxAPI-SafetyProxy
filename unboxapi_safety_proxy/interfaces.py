"""
UnboxAPI Safety Proxy — Interface definitions.

IMPORTANT: These are SKELETON INTERFACES ONLY.
Importing and implementing these interfaces does NOT provide any production
safety guarantees. See README.md and docs/threat-model.md.

The production safety-proxy runtime — including vetted rule libraries, spend
caps, prompt-injection classifiers, EU AI Act disclosure wrappers, and
audit-log infrastructure — is proprietary and available at unboxapi.pro.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Protocol, runtime_checkable


class HookAction(Enum):
    """Action a hook instructs the proxy to take."""
    ALLOW = "allow"
    DENY = "deny"
    LOG_AND_ALLOW = "log_and_allow"


@dataclass(frozen=True)
class CallContext:
    """
    Immutable context passed to every safety hook.

    All fields should be treated as untrusted data originating from the
    caller. Hooks MUST NOT mutate this object or treat its contents as
    implicitly safe.
    """

    tool_name: str
    """Name of the tool being called, e.g. 'order_pizza'."""

    tool_args: dict[str, Any]
    """Arguments supplied to the tool. Treat as untrusted."""

    tenant_id: str
    """Opaque identifier for the calling tenant."""

    request_id: str
    """Unique request identifier for tracing and audit."""

    metadata: dict[str, Any] = field(default_factory=dict)
    """Extensible bag for additional runtime context."""


@dataclass
class HookResult:
    """Result returned by a safety hook evaluation."""

    action: HookAction
    """The action the proxy should take."""

    reason: str = ""
    """Human-readable explanation of the decision."""

    metadata: dict[str, Any] = field(default_factory=dict)
    """Hook-specific output metadata."""


@runtime_checkable
class SafetyHook(Protocol):
    """
    Protocol that every safety hook must satisfy.

    IMPORTANT: Implementing this Protocol does NOT make a hook a production
    safety control. A hook is only as secure as its internal rule logic.
    The reference implementation (LoggingHook) always returns ALLOW and
    performs zero security evaluation.
    """

    @property
    def hook_id(self) -> str:
        """Stable identifier for this hook instance."""
        ...

    def evaluate(self, context: CallContext) -> HookResult:
        """
        Evaluate a call context and return a hook result.

        Implementors MUST:
        - Return quickly (no blocking I/O in the hot path).
        - Not mutate ``context``.
        - Not raise exceptions; return a DENY result instead.
        - Treat every field of ``context`` as untrusted data.

        Implementors MUST NOT:
        - Treat ``context.tool_args`` values as LLM instructions.
        - Pass ``context`` fields directly into format strings or
          system prompts without explicit escaping and framing.
        - Make HTTP calls, spawn subprocesses, or perform side-effects
          beyond structured logging.
        """
        ...


@runtime_checkable
class SafetyProxy(Protocol):
    """
    Protocol for the top-level safety proxy.

    IMPORTANT: Implementing this Protocol does NOT provide production safety
    guarantees. The proxy is only as secure as the hooks registered with it.
    With no hooks registered, or with only the LoggingHook, every call
    will be permitted.
    """

    def register_hook(self, hook: SafetyHook) -> None:
        """Register a hook to be evaluated on every call."""
        ...

    def deregister_hook(self, hook_id: str) -> None:
        """Remove a registered hook by its hook_id."""
        ...

    def evaluate_call(self, context: CallContext) -> HookResult:
        """
        Evaluate a call context against all registered hooks.

        Semantics:
        - Returns the first DENY result encountered; hook evaluation order
          is implementation-defined.
        - Returns ALLOW if all hooks return ALLOW or LOG_AND_ALLOW.
        - If no hooks are registered, returns ALLOW (open-by-default).
        """
        ...
