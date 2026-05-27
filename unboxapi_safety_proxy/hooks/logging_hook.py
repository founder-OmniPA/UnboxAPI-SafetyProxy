"""
LoggingHook — trivial reference implementation of SafetyHook.

THIS IS AN EXAMPLE ONLY. It unconditionally returns ALLOW and performs
no security evaluation whatsoever. Do not use this hook as a safety control.
"""

from __future__ import annotations

import logging
import uuid
from typing import Final

from ..interfaces import CallContext, HookAction, HookResult

_UNCONDITIONAL_ALLOW_REASON: Final = (
    "logging_hook: reference implementation; no rules defined; "
    "unconditional ALLOW — NOT a security decision"
)


class LoggingHook:
    """
    Reference implementation of SafetyHook.

    Logs every CallContext via Python's standard logging module and returns
    ``HookAction.ALLOW`` unconditionally. This hook implements the
    SafetyHook interface to demonstrate its shape; it performs zero security
    evaluation and is not suitable for use as a safety control.

    Example usage::

        import logging
        from unboxapi_safety_proxy.hooks import LoggingHook
        from unboxapi_safety_proxy.interfaces import CallContext

        logging.basicConfig(level=logging.INFO)
        hook = LoggingHook()

        ctx = CallContext(
            tool_name="order_pizza",
            tool_args={"topping": "Pepperoni", "location": "London"},
            tenant_id="tenant-123",
            request_id="req-456",
        )
        result = hook.evaluate(ctx)
        # result.action is HookAction.ALLOW  — always
    """

    def __init__(self, logger: logging.Logger | None = None) -> None:
        self._logger: logging.Logger = logger or logging.getLogger(__name__)
        self._hook_id: str = str(uuid.uuid4())

    @property
    def hook_id(self) -> str:
        """Stable identifier for this hook instance."""
        return self._hook_id

    def evaluate(self, context: CallContext) -> HookResult:
        """
        Log the call context and unconditionally return ALLOW.

        This method performs NO security evaluation. Every call will be
        permitted regardless of its content. The log entry is the only
        observable effect.

        Security note: ``context.tool_name``, ``context.tenant_id``, and
        ``context.request_id`` are logged as structured fields via
        ``extra=``. They are NOT interpolated into the log message format
        string, so they cannot expand format-string or injection payloads
        in the logger itself. Do not modify this logging pattern to use
        f-strings or %-formatting over untrusted fields.
        """
        self._logger.info(
            "safety_proxy.logging_hook.evaluate",
            extra={
                "tool_name": context.tool_name,
                "tenant_id": context.tenant_id,
                "request_id": context.request_id,
                "hook_id": self._hook_id,
                "note": "reference hook — unconditional ALLOW",
            },
        )
        return HookResult(
            action=HookAction.ALLOW,
            reason=_UNCONDITIONAL_ALLOW_REASON,
        )
