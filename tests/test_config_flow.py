"""
Drive every sign-in path through Home Assistant's flow manager.

Only the HTTP boundary is replaced: Auth0's token, userinfo and JWKS endpoints
answer from ``aioclient_mock``. The flow handler, HA's OAuth2 helper and the
integration's identity code all run for real. No test here reads the clock.
"""

from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

import pytest
from homeassistant.config_entries import SOURCE_REAUTH, SOURCE_USER
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import config_entry_oauth2_flow as oauth

from custom_components.airbeld.const import (
    DEFAULT_API_BASE,
    DOMAIN,
    OAUTH2_CLIENT_ID,
    OAUTH2_TOKEN,
)
from custom_components.airbeld.identity import account_id

USERINFO = "https://auth.embiodiagnostics.eu/userinfo"
JWKS = "https://auth.embiodiagnostics.eu/.well-known/jwks.json"
FRESH = "fresh-test-only"

pytestmark = pytest.mark.usefixtures("current_request_with_host")


async def start_user(hass):
    """Start a sign-in the way the "Add integration" dialog does."""
    return await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )


async def start_reauth(hass, entry):
    """Start reauthentication and confirm it, as the repair dialog does."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_REAUTH, "entry_id": entry.entry_id},
        data=entry.data,
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "reauth_confirm"
    # Opening the confirm step without submitting it shows the same form again.
    result = await hass.config_entries.flow.async_configure(result["flow_id"])
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "reauth_confirm"
    return await hass.config_entries.flow.async_configure(result["flow_id"], {})


async def authorize(hass, aioclient_mock, result):
    """Return from Auth0 as HA's callback view does, then exchange the code."""
    assert result["type"] is FlowResultType.EXTERNAL_STEP
    query = parse_qs(urlparse(result["url"]).query)
    state = oauth._decode_jwt(hass, query["state"][0])
    assert state["flow_id"] == result["flow_id"]
    aioclient_mock.post(
        OAUTH2_TOKEN,
        json={
            "access_token": FRESH,
            "refresh_token": "refresh-test-only",
            "expires_in": 3600,
            "token_type": "Bearer",
        },
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"state": state, "code": "test-code"}
    )
    assert result["type"] is FlowResultType.EXTERNAL_STEP_DONE
    return await hass.config_entries.flow.async_configure(result["flow_id"])


def legacy(hass, entry):
    """Turn the fixture entry into a 0.1.2 one: no subject, an unreadable token."""
    hass.config_entries.async_update_entry(
        entry,
        data={key: value for key, value in entry.data.items() if key != "sub"}
        | {"token": {"access_token": "not-a-jwt", "expires_at": 1}},
    )


async def test_user_flow_creates_entry(hass, aioclient_mock):
    aioclient_mock.get(USERINFO, json={"sub": "auth0|one"})
    result = await start_user(hass)
    query = parse_qs(urlparse(result["url"]).query)
    assert query["client_id"] == [OAUTH2_CLIENT_ID]
    assert query["scope"] == ["openid profile email offline_access"]
    assert query["audience"] == ["https://airbeld-drf/api"]
    assert query["code_challenge_method"] == ["S256"]
    assert query["redirect_uri"] == ["https://example.com/auth/external/callback"]
    with patch(
        "custom_components.airbeld.async_setup_entry", return_value=True
    ) as setup:
        result = await authorize(hass, aioclient_mock, result)
        await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "airbeld™"
    assert result["data"]["sub"] == "auth0|one"
    assert result["data"]["environment"] == DEFAULT_API_BASE
    assert result["data"]["auth_implementation"] == DOMAIN
    assert result["data"]["token"]["access_token"] == FRESH
    (entry,) = hass.config_entries.async_entries(DOMAIN)
    assert entry.unique_id == account_id(DEFAULT_API_BASE, "auth0|one")
    assert setup.call_count == 1
    # The subject came from userinfo, asked with the token just issued.
    userinfo = [call for call in aioclient_mock.mock_calls if str(call[1]) == USERINFO]
    assert [call[3]["Authorization"] for call in userinfo] == [f"Bearer {FRESH}"]


async def test_user_flow_aborts_when_account_is_configured(
    hass, coordinator, aioclient_mock
):
    entry = coordinator.entry
    hass.config_entries.async_update_entry(
        entry, unique_id=account_id(DEFAULT_API_BASE, coordinator.subject)
    )
    aioclient_mock.get(USERINFO, json={"sub": coordinator.subject})
    result = await authorize(hass, aioclient_mock, await start_user(hass))
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"
    assert hass.config_entries.async_entries(DOMAIN) == [entry]
    assert entry.data["token"]["access_token"] == "test-only"  # noqa: S105 — dummy fixture token


@pytest.mark.parametrize(
    ("status", "reason"), [(401, "oauth_error"), (503, "cannot_connect")]
)
async def test_user_flow_identity_errors(hass, aioclient_mock, status, reason):
    aioclient_mock.get(USERINFO, status=status)
    result = await authorize(hass, aioclient_mock, await start_user(hass))
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == reason
    assert hass.config_entries.async_entries(DOMAIN) == []


async def test_reauth_confirm_then_success(hass, coordinator, aioclient_mock):
    entry = coordinator.entry
    aioclient_mock.get(USERINFO, json={"sub": coordinator.subject})
    result = await start_reauth(hass, entry)
    with patch.object(hass.config_entries, "async_schedule_reload") as reload:
        result = await authorize(hass, aioclient_mock, result)
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reauth_successful"
    reload.assert_called_once_with(entry.entry_id)
    assert entry.data["token"]["access_token"] == FRESH
    assert entry.data["sub"] == coordinator.subject
    assert entry.data["environment"] == coordinator.environment
    assert hass.config_entries.async_entries(DOMAIN) == [entry]


async def test_reauth_with_a_different_account_aborts(
    hass, coordinator, aioclient_mock
):
    entry = coordinator.entry
    aioclient_mock.get(USERINFO, json={"sub": "auth0|other"})
    with patch.object(hass.config_entries, "async_schedule_reload") as reload:
        result = await authorize(hass, aioclient_mock, await start_reauth(hass, entry))
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "wrong_account"
    reload.assert_not_called()
    assert entry.data["token"]["access_token"] == "test-only"  # noqa: S105 — dummy fixture token
    assert entry.data["sub"] == coordinator.subject


@pytest.mark.parametrize(
    ("status", "reason"), [(401, "oauth_error"), (503, "cannot_connect")]
)
async def test_reauth_identity_errors(
    hass, coordinator, aioclient_mock, status, reason
):
    entry = coordinator.entry
    aioclient_mock.get(USERINFO, status=status)
    result = await authorize(hass, aioclient_mock, await start_reauth(hass, entry))
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == reason
    assert entry.data["token"]["access_token"] == "test-only"  # noqa: S105 — dummy fixture token


@pytest.mark.parametrize(
    ("jwks", "reason"),
    [
        # The key set answers, but the stored token is not a signed JWT.
        ({"json": {"keys": []}}, "oauth_error"),
        ({"status": 503}, "cannot_connect"),
    ],
)
async def test_legacy_reauth_identity_errors(
    hass, coordinator, aioclient_mock, jwks, reason
):
    entry = coordinator.entry
    legacy(hass, entry)
    # The new sign-in itself succeeds; only the stored 0.1.2 token fails.
    aioclient_mock.get(USERINFO, json={"sub": "auth0|one"})
    aioclient_mock.get(JWKS, **jwks)
    result = await authorize(hass, aioclient_mock, await start_reauth(hass, entry))
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == reason
    assert "sub" not in entry.data
    assert entry.data["token"]["access_token"] == "not-a-jwt"  # noqa: S105 — dummy fixture token
    assert [str(call[1]) for call in aioclient_mock.mock_calls][-1] == JWKS
