"""Vestibular domain errors. Codes are stable; the UI translates them."""

from __future__ import annotations

from ent.core.errors.codes import ErrorCode
from ent.core.errors.exceptions import ConflictError, NotFoundError, ValidationError


class VestibularLabResultNotFoundError(NotFoundError):
    code = ErrorCode.VESTIBULAR_NOT_FOUND

    def __init__(self, *, public_id: str | None = None) -> None:
        if public_id is None:
            super().__init__(resource="vestibular_lab_result")
            return
        super().__init__(resource="vestibular_lab_result", publicId=public_id)


class VestibularAssessmentNotFoundError(NotFoundError):
    code = ErrorCode.VESTIBULAR_NOT_FOUND

    def __init__(self, *, public_id: str | None = None) -> None:
        if public_id is None:
            super().__init__(resource="vestibular_assessment")
            return
        super().__init__(resource="vestibular_assessment", publicId=public_id)


class VestibularVersionConflictError(ConflictError):
    code = ErrorCode.VESTIBULAR_VERSION_CONFLICT

    def __init__(self, *, server_version: int, client_version: int) -> None:
        super().__init__(serverVersion=server_version, clientVersion=client_version)


class VestibularIdempotencyMismatchError(ConflictError):
    code = ErrorCode.VESTIBULAR_IDEMPOTENCY_MISMATCH


class VestibularInvalidHistoryError(ValidationError):
    code = ErrorCode.VESTIBULAR_INVALID_HISTORY

    def __init__(self, *, reason: str) -> None:
        super().__init__(reason=reason)
