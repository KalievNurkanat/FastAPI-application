from core.config import settings
from core.models.users import User
from google import genai
from google.genai import types

from api.ai_model.chat_needs import create_message, get_messages
from api.ai_model.pydantic import AIChatResponse
from api.ai_model.tool_calling import get_orders_tool_for_user, get_products

client = genai.Client(api_key=settings.gemini.api_key)

async def gemini_chat(
    request: str,
    user: User,
) -> AIChatResponse:
    history_db = await get_messages(user=user)
    history = [
        types.Content(
            role="model" if msg["role"] == "AI" else "user",
            parts=[
                types.Part.from_text(text=msg["message"])
            ]
        )
        for msg in history_db
    ]
    chat = client.aio.chats.create(
        model="gemini-3.5-flash-lite",
        config=types.GenerateContentConfig(  
            tools=[get_products, get_orders_tool_for_user(user.id)],
        ),
        history=history
    )
    await create_message(
        conversation_id=1,
        role="user",
        user_id=user.id,
        message=request
    )
    response = await chat.send_message(request) 
    await create_message(
        conversation_id=1,
        role="AI",
        user_id=user.id,
        message=response.text,
    )
  
    return {"AI": response.text}


