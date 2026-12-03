import asyncio

import pytest

from backend.app.core.exceptions import AppError
from backend.app.schemas.feedback import FeedbackType
from backend.app.services.feedback_service import FeedbackService


class FakeDocuments:
    async def find_owned(self, document_id: str, user_id: str) -> dict:
        return {"id": document_id}


class FakeFeedback:
    async def create(self, user_id: str, payload: dict) -> dict:
        return payload


def make_service() -> FeedbackService:
    service = FeedbackService()
    service.documents = FakeDocuments()
    service.feedback = FakeFeedback()
    return service


def test_non_helpful_feedback_without_text_returns_bad_request() -> None:
    payload = {
        "document_id": "doc-1",
        "question": "Question",
        "original_answer": "Answer",
        "feedback_type": FeedbackType.incorrect_answer,
        "correction": None,
        "comment": None,
    }

    with pytest.raises(AppError) as error:
        asyncio.run(make_service().submit("user-1", payload))

    assert error.value.status_code == 400
    assert error.value.detail == "Add a correction or comment so the team can review your feedback"


def test_helpful_feedback_without_optional_text_is_accepted() -> None:
    payload = {
        "document_id": "doc-1",
        "question": "Question",
        "original_answer": "Answer",
        "feedback_type": FeedbackType.helpful,
        "correction": None,
        "comment": None,
    }

    result = asyncio.run(make_service().submit("user-1", payload))

    assert result["feedback_type"] == "helpful"
    assert result["correction"] is None
    assert result["comment"] is None
