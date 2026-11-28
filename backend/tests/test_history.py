from unittest.mock import patch
from fastapi import status
import pytest
import pytest


@pytest.mark.asyncio
async def test_add_history_success(client, create_poll_and_user):
    """Test adding a suggestion/history successfully with mocked AI response"""
    user, headers, poll = create_poll_and_user

    payload = {
        "event_type": "Birthday",
        "recipient_relation": "Family",
        "recipient_age": 25,
        "recipient_hobbies": "Music",
        "gift_type": "Fun",
        "budget_range": 100,
    }

    # Mock the AI suggestion service response
    mock_suggestions = [
        {"name": "Portable Bluetooth Speaker", "category": ["Family", "Music", "Fun"]},
        {"name": "Concert Tickets", "category": ["Family", "Music", "Fun"]},
        {"name": "Vinyl Record Player", "category": ["Family", "Music", "Fun"]},
        {
            "name": "Subscription to a Music Streaming Service",
            "category": ["Family", "Music", "Fun"],
        },
        {"name": "Karaoke Machine", "category": ["Family", "Music", "Fun"]},
    ]

    with patch("app.api.routes.suggestion.ai_prompt") as mock_generate:
        mock_generate.return_value = mock_suggestions

        response = await client.post(
            f"/polls/{poll.uuid}/products/suggestion", headers=headers, json=payload
        )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()

    assert isinstance(data, list)
    assert len(data) == 5
    assert data[0]["name"] == "Portable Bluetooth Speaker"
    assert data[0]["category"] == ["Family", "Music", "Fun"]


@pytest.mark.asyncio
async def test_add_history_with_partial_mock(client, create_poll_and_user):
    """Test adding suggestion with only AI service mocked"""
    user, headers, poll = create_poll_and_user

    payload = {
        "event_type": "Birthday",
        "recipient_relation": "Family",
        "recipient_age": 25,
        "recipient_hobbies": "Music",
        "gift_type": "Fun",
        "budget_range": 100,
    }

    mock_suggestions = [
        {"name": "Portable Bluetooth Speaker", "category": ["Family", "Music", "Fun"]},
        {"name": "Concert Tickets", "category": ["Family", "Music", "Fun"]},
    ]

    with patch("app.api.routes.suggestion.ai_prompt", return_value=mock_suggestions):
        response = await client.post(
            f"/polls/{poll.uuid}/products/suggestion", headers=headers, json=payload
        )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) >= 2
    assert all("name" in item and "category" in item for item in data)


@pytest.mark.asyncio
async def test_add_history_unauthorized(client, create_poll_and_user):
    """Test adding suggestions without authentication"""
    user, headers, poll = create_poll_and_user

    payload = {
        "event_type": "Birthday",
        "recipient_relation": "Family",
        "recipient_age": 25,
        "recipient_hobbies": "Music",
        "gift_type": "Fun",
        "budget_range": 100,
    }

    response = await client.post(
        f"/polls/{poll.uuid}/products/suggestion", json=payload
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_add_history_missing_required_fields(client, create_poll_and_user):
    """Test adding suggestions with missing required payload fields"""
    user, headers, poll = create_poll_and_user

    payload = {
        "event_type": "Birthday",
        # Missing other required fields
    }

    response = await client.post(
        f"/polls/{poll.uuid}/products/suggestion", headers=headers, json=payload
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_ai_prompt_uses_mock_when_enabled():
    """With USE_MOCK_AI on, ai_prompt returns mock ideas and never calls Gemini"""
    from app.services import suggestion

    with patch.object(suggestion.settings, "USE_MOCK_AI", True), patch.object(
        suggestion.client.models, "generate_content"
    ) as mock_gemini:
        result = suggestion.ai_prompt("Birthday", "Family", 25, "music", "fun", 100)

    mock_gemini.assert_not_called()
    assert len(result) == 5
    assert result[0] == {"name": "Music Starter Kit", "category": ["Family", "music", "fun"]}


def test_ai_prompt_calls_gemini_when_mock_disabled():
    """With USE_MOCK_AI off, ai_prompt goes to the real Gemini client"""
    from app.services import suggestion

    with patch.object(suggestion.settings, "USE_MOCK_AI", False), patch.object(
        suggestion.client.models, "generate_content"
    ) as mock_gemini, patch.object(
        suggestion, "extract_json_from_gemini", return_value=[{"name": "Real Gift"}]
    ):
        result = suggestion.ai_prompt("Birthday", "Family", 25, "music", "fun", 100)

    mock_gemini.assert_called_once()
    assert result == [{"name": "Real Gift"}]


@pytest.mark.asyncio
async def test_mock_status_reports_mocked_services(client, create_poll_and_user):
    """/mock-status tells the frontend which paid APIs are mocked"""
    from app.core.config import settings

    user, headers, poll = create_poll_and_user

    with patch.object(settings, "USE_MOCK_AI", True):
        response = await client.get("/mock-status", headers=headers)
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"gemini": True, "amazon_search": True}

    with patch.object(settings, "USE_MOCK_AI", False):
        response = await client.get("/mock-status", headers=headers)
    assert response.json() == {"gemini": False, "amazon_search": True}
