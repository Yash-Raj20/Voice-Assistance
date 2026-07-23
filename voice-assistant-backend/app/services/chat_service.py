"""
Chat Service

Handles retrieving conversations, saving messages, and interacting with the AI agent.
"""

from typing import List, Optional

from fastapi import HTTPException, status
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from app.ai.agent import agent_graph
from app.core.logging import get_logger
from app.models.chat import Conversation, Message, MessageRole
from app.models.user import User

logger = get_logger(__name__)


class ChatService:
    """Service class for chat operations."""

    @staticmethod
    async def get_or_create_conversation(user: User, title: str = "New Conversation") -> Conversation:
        """Retrieves the most recent active conversation or creates a new one."""
        # Simple strategy: Find latest active conversation. If none, create one.
        conversation = await Conversation.find_one(
            Conversation.user.id == user.id,
            Conversation.is_active == True
        ).sort("-created_at")

        if not conversation:
            conversation = Conversation(user=user, title=title)
            await conversation.insert()
            logger.info("Created new conversation", user_id=str(user.id), conversation_id=str(conversation.id))

        return conversation

    @staticmethod
    async def get_conversation_history(conversation_id: str, user: User) -> List[Message]:
        """Gets all messages for a specific conversation."""
        from beanie import PydanticObjectId
        
        try:
            conv_obj_id = PydanticObjectId(conversation_id)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid conversation ID format")

        conversation = await Conversation.get(conv_obj_id)
        if not conversation or str(conversation.user.id) != str(user.id):
            raise HTTPException(status_code=404, detail="Conversation not found")

        messages = await Message.find(Message.conversation.id == conv_obj_id).sort("created_at").to_list()
        return messages

    @staticmethod
    async def process_user_message(user: User, content: str, conversation_id: Optional[str] = None) -> Message:
        """Processes a new user message, gets AI response, and saves both to DB."""
        if conversation_id:
            from beanie import PydanticObjectId
            try:
                conv_obj_id = PydanticObjectId(conversation_id)
                conversation = await Conversation.get(conv_obj_id)
                if not conversation or str(conversation.user.id) != str(user.id):
                    raise HTTPException(status_code=404, detail="Conversation not found")
            except Exception:
                raise HTTPException(status_code=400, detail="Invalid conversation ID")
        else:
            conversation = await ChatService.get_or_create_conversation(user)

        # 1. Save Human Message to DB
        human_msg_db = Message(
            conversation=conversation,
            role=MessageRole.USER,
            content=content
        )
        await human_msg_db.insert()

        # 2. Fetch history for LangChain context
        db_history = await Message.find(Message.conversation.id == conversation.id).sort("created_at").to_list()
        
        # Convert DB messages to LangChain messages
        lc_messages = []
        for msg in db_history:
            if msg.role == MessageRole.USER:
                lc_messages.append(HumanMessage(content=msg.content))
            elif msg.role == MessageRole.ASSISTANT:
                lc_messages.append(AIMessage(content=msg.content))
            elif msg.role == MessageRole.SYSTEM:
                lc_messages.append(SystemMessage(content=msg.content))

        # 3. Invoke LangGraph Agent
        try:
            logger.info("Invoking AI Agent", user_id=str(user.id))
            result = await agent_graph.ainvoke({"messages": lc_messages})
            ai_response = result["messages"][-1].content
        except Exception as e:
            logger.error("Error from AI agent", error=str(e), user_id=str(user.id))
            raise HTTPException(status_code=503, detail="AI Service is currently unavailable")

        # 4. Save AI Response to DB
        ai_msg_db = Message(
            conversation=conversation,
            role=MessageRole.ASSISTANT,
            content=ai_response
        )
        await ai_msg_db.insert()
        
        # Update conversation timestamp
        await conversation.save()

        return ai_msg_db
