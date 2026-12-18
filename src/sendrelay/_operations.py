"""Every API operation, defined once as a request. Sync and async resources both use these."""

from __future__ import annotations

from typing import Any, Mapping, Optional
from urllib.parse import quote

from ._errors import ValidationError
from ._http import Request


def _id(value: str, name: str) -> str:
    if not value:
        raise ValidationError(f"{name} is required", name)
    return quote(value, safe="")


def tasks_quote(body: Mapping[str, Any]) -> Request:
    return Request("POST", "/sdk/tasks/quote", body=dict(body))


def tasks_create(body: Mapping[str, Any], idempotency_key: Optional[str]) -> Request:
    headers = {"Idempotency-Key": idempotency_key} if idempotency_key else {}
    return Request("POST", "/sdk/tasks", body=dict(body), headers=headers)


def tasks_list(query: Optional[Mapping[str, Any]]) -> Request:
    return Request("GET", "/sdk/tasks", query=query)


def tasks_get(task_id: str) -> Request:
    return Request("GET", f"/sdk/tasks/{_id(task_id, 'task_id')}")


def tasks_get_by_external_id(external_id: str) -> Request:
    return Request("GET", f"/sdk/tasks/by-external-id/{_id(external_id, 'external_id')}")


def tasks_update(task_id: str, body: Mapping[str, Any]) -> Request:
    return Request("PATCH", f"/sdk/tasks/{_id(task_id, 'task_id')}", body=dict(body))


def tasks_tracking_link(task_id: str, body: Optional[Mapping[str, Any]]) -> Request:
    return Request("POST", f"/sdk/tasks/{_id(task_id, 'task_id')}/tracking-link", body=dict(body or {}))


def tasks_events(task_id: str) -> Request:
    return Request("GET", f"/sdk/tasks/{_id(task_id, 'task_id')}/events")


def events_list(query: Optional[Mapping[str, Any]]) -> Request:
    params = dict(query or {})
    types = params.get("types")
    if isinstance(types, (list, tuple)):
        if types:
            params["types"] = ",".join(types)
        else:
            params.pop("types")
    return Request("GET", "/sdk/events", query=params)


def webhooks_redeliver(webhook_id: str, body: Mapping[str, Any]) -> Request:
    return Request("POST", f"/sdk/webhooks/{_id(webhook_id, 'webhook_id')}/redeliver", body=dict(body))


def _claim(task_id: str) -> str:
    return f"/sdk/tasks/{_id(task_id, 'task_id')}/claim"


def claims_get(task_id: str) -> Request:
    return Request("GET", _claim(task_id))


def claims_create_upload(task_id: str, body: Mapping[str, Any]) -> Request:
    return Request("POST", f"{_claim(task_id)}/evidence", body=dict(body))


def claims_file(task_id: str, body: Mapping[str, Any]) -> Request:
    return Request("POST", _claim(task_id), body=dict(body))


def claims_respond(task_id: str, body: Mapping[str, Any]) -> Request:
    return Request("POST", f"{_claim(task_id)}/respond", body=dict(body))


def claims_withdraw(task_id: str) -> Request:
    return Request("POST", f"{_claim(task_id)}/withdraw")


def tasks_cancel(task_id: str, body: Optional[Mapping[str, Any]]) -> Request:
    return Request("DELETE", f"/sdk/tasks/{_id(task_id, 'task_id')}/cancel", body=dict(body) if body else None)


def tasks_assign(task_id: str, body: Mapping[str, Any]) -> Request:
    return Request("POST", f"/sdk/tasks/{_id(task_id, 'task_id')}/assign", body=dict(body))


def tasks_available_riders(task_id: str, query: Optional[Mapping[str, Any]]) -> Request:
    return Request("GET", f"/sdk/tasks/{_id(task_id, 'task_id')}/available-riders", query=query)


def tasks_rate(task_id: str, body: Mapping[str, Any]) -> Request:
    return Request("POST", f"/sdk/tasks/{_id(task_id, 'task_id')}/ratings", body=dict(body))


def tasks_dispute(task_id: str, body: Mapping[str, Any]) -> Request:
    return Request("POST", f"/sdk/tasks/{_id(task_id, 'task_id')}/dispute", body=dict(body))


def tasks_simulate_advance(task_id: str) -> Request:
    return Request("POST", f"/sdk/tasks/{_id(task_id, 'task_id')}/simulate/advance")


def webhooks_create(body: Mapping[str, Any]) -> Request:
    return Request("POST", "/sdk/webhooks", body=dict(body))


def webhooks_list() -> Request:
    return Request("GET", "/sdk/webhooks")


def webhooks_get(webhook_id: str) -> Request:
    return Request("GET", f"/sdk/webhooks/{_id(webhook_id, 'webhook_id')}")


def webhooks_update(webhook_id: str, body: Mapping[str, Any]) -> Request:
    return Request("PUT", f"/sdk/webhooks/{_id(webhook_id, 'webhook_id')}", body=dict(body))


def webhooks_delete(webhook_id: str) -> Request:
    return Request("DELETE", f"/sdk/webhooks/{_id(webhook_id, 'webhook_id')}")


def auth_create_websocket_token(body: Mapping[str, Any]) -> Request:
    scope = list(body.get("scope") or [])
    if not scope:
        raise ValidationError("scope must contain at least one resource", "scope")
    for resource in scope:
        parts = str(resource).split(":")
        if len(parts) != 2:
            raise ValidationError(
                f'Invalid scope format: "{resource}". Expected "type:id" (e.g., "task:abc123")', "scope"
            )
        kind, ident = parts
        if not kind or not ident:
            raise ValidationError(f'Invalid scope format: "{resource}". Both type and id must be non-empty', "scope")
        if kind == "task" and len(ident.split(",")) > 5:
            raise ValidationError(f'Scoped tasks cannot exceed 5 per scope entry: "{resource}"', "scope")
    expires_in = body.get("expiresIn")
    if expires_in is not None and not 60 <= expires_in <= 7200:
        raise ValidationError("expiresIn must be between 60 and 7200 seconds", "expiresIn")
    return Request(
        "POST",
        "/auth/websocket-token",
        body={"scope": scope, "expiresIn": expires_in if expires_in is not None else 1800},
    )


def presence_get(query: Mapping[str, Any]) -> Request:
    params = dict(query)
    vehicles = params.get("vehicleType")
    if isinstance(vehicles, (list, tuple)):
        if vehicles:
            params["vehicleType"] = ",".join(vehicles)
        else:
            del params["vehicleType"]
    return Request("GET", "/sdk/presence", query=params)


# ─── Errands ─────────────────────────────────────────────────────────────────


def errands_options() -> Request:
    return Request("GET", "/sdk/errands/options")


def tasks_approvals(task_id: str) -> Request:
    return Request("GET", f"/sdk/tasks/{_id(task_id, 'task_id')}/approvals")


def tasks_decide_approval(task_id: str, approval_id: str, body: Mapping[str, Any]) -> Request:
    path = f"/sdk/tasks/{_id(task_id, 'task_id')}/approvals/{_id(approval_id, 'approval_id')}"
    return Request("POST", path, body=dict(body))


def tasks_skip_stage(task_id: str, stage_index: int) -> Request:
    if isinstance(stage_index, bool) or not isinstance(stage_index, int) or stage_index < 0:
        raise ValidationError("stage_index must be a whole number from 0", "stage_index")
    return Request("POST", f"/sdk/tasks/{_id(task_id, 'task_id')}/stages/{stage_index}/skip")


def tasks_view_file(task_id: str, file_url: str) -> Request:
    if not file_url:
        raise ValidationError("file_url is required", "file_url")
    return Request("POST", f"/sdk/tasks/{_id(task_id, 'task_id')}/files/view", body={"fileUrl": file_url})


# ─── Account, wallet and the key ─────────────────────────────────────────────


def account_get() -> Request:
    return Request("GET", "/sdk/account")


def account_update_branding(body: Mapping[str, Any]) -> Request:
    return Request("PATCH", "/sdk/account/branding", body=dict(body))


def account_create_logo_upload(body: Mapping[str, Any]) -> Request:
    return Request("POST", "/sdk/account/branding/logo-upload", body=dict(body))


def wallet_get() -> Request:
    return Request("GET", "/sdk/wallet")


def wallet_list_transactions(query: Optional[Mapping[str, Any]]) -> Request:
    return Request("GET", "/sdk/wallet/transactions", query=query)


def wallet_create_topup(body: Mapping[str, Any], idempotency_key: Optional[str]) -> Request:
    headers = {"Idempotency-Key": idempotency_key} if idempotency_key else {}
    return Request("POST", "/sdk/wallet/topups", body=dict(body), headers=headers)


def wallet_get_topup(topup_id: str) -> Request:
    return Request("GET", f"/sdk/wallet/topups/{_id(topup_id, 'topup_id')}")


def api_key_revoke() -> Request:
    return Request("DELETE", "/sdk/api-key")
