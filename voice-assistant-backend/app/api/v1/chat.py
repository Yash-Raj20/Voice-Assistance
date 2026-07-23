"""
Chat API Endpoints
"""

from typing import List, Optional

from fastapi import APIRouter, status
from pydantic import BaseModel, Field

from app.dependencies.auth import CurrentUser
from app.schemas.common import APIResponse
from app.services.chat_service import ChatService

router = APIRouter(prefix="/chat", tags=["Chat"])


# Request & Response Schemas

class ChatMessageRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000, description="The user's message text")
    conversation_id: Optional[str] = Field(None, description="Optional conversation ID to continue a thread")


class MessageResponse(BaseModel):
    id: str
    role: str
    content: str
    created_at: str


class ChatResponse(BaseModel):
    message: MessageResponse
    conversation_id: str


@router.post("", response_model=APIResponse[ChatResponse], status_code=status.HTTP_200_OK)
async def send_message(
    request: ChatMessageRequest, 
    current_user: CurrentUser
) -> APIResponse[ChatResponse]:
    """Send a message to the AI and get a response."""
    
    # Process message and get AI response
    ai_msg = await ChatService.process_user_message(
        user=current_user,
        content=request.content,
        conversation_id=request.conversation_id
    )

    msg_response = MessageResponse(
        id=str(ai_msg.id),
        role=ai_msg.role,
        content=ai_msg.content,
        created_at=ai_msg.created_at.isoformat()
    )

    return APIResponse(
        success=True,
        message="Message processed",
        data=ChatResponse(
            message=msg_response,
            conversation_id=str(ai_msg.conversation.id)
        )
    )

@router.get("/conversations/{conversation_id}", response_model=APIResponse[List[MessageResponse]])
async def get_conversation_history(
    conversation_id: str,
    current_user: CurrentUser
) -> APIResponse[List[MessageResponse]]:
    """Retrieve history of a specific conversation."""
    
    messages = await ChatService.get_conversation_history(conversation_id, current_user)
    
    history = [
        MessageResponse(
            id=str(msg.id),
            role=msg.role,
            content=msg.content,
            created_at=msg.created_at.isoformat()
        )
        for msg in messages
    ]

    return APIResponse(
        success=True,
        message="Conversation retrieved",
        data=history
    )
