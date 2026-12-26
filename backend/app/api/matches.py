from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.core.dependencies import get_current_user
from app.schemas.chat import MessageCreate, MessageResponse
from app.services.chat_service import chat_service
from app.services.match_service import match_service

router = APIRouter(prefix="/matches", tags=["Matches"])


@router.post("/like/{user_id}", status_code=status.HTTP_200_OK)
def like_user(user_id: str, current_user: dict = Depends(get_current_user)):
    try:
        return match_service.like_profile(current_user["id"], user_id)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error


@router.post("/pass/{user_id}", status_code=status.HTTP_200_OK)
def pass_user(user_id: str, current_user: dict = Depends(get_current_user)):
    try:
        return match_service.pass_profile(current_user["id"], user_id)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error


@router.get("", status_code=status.HTTP_200_OK)
def list_matches(current_user: dict = Depends(get_current_user)):
    return chat_service.get_conversations(current_user["id"])


@router.get("/{match_id}/messages")
def list_match_messages(
    match_id: str,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(get_current_user),
):
    try:
        return chat_service.get_messages_for_match(match_id, current_user["id"], limit, offset)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found") from error


@router.post("/{match_id}/messages", status_code=status.HTTP_201_CREATED, response_model=MessageResponse)
def create_match_message(
    match_id: str,
    payload: MessageCreate,
    current_user: dict = Depends(get_current_user),
):
    try:
        return chat_service.send_message(match_id, current_user["id"], payload.content)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found") from error


@router.patch("/{match_id}/messages/read")
def mark_match_messages_read(match_id: str, current_user: dict = Depends(get_current_user)):
    try:
        updated_count = chat_service.mark_messages_read(match_id, current_user["id"])
        return {"updated_count": updated_count}
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found") from error
