from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Optional
from agent import SHLAssessmentAgent
from config import MAX_TURNS, MAX_RECOMMENDATIONS
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="SHL Assessment Agent",
    description="Conversational agent for SHL assessment selection",
    version="1.0.0"
)

# Initialize agent
agent = SHLAssessmentAgent()

# ============================================================================
# Pydantic Models for Request/Response Schema
# ============================================================================

class Message(BaseModel):
    """Individual message in conversation."""
    role: str = Field(..., description="'user' or 'assistant'")
    content: str = Field(..., description="Message text")

class ChatRequest(BaseModel):
    """POST /chat request schema."""
    messages: List[Message] = Field(..., description="Conversation history")

class AssessmentRecommendation(BaseModel):
    """Individual assessment recommendation."""
    name: str = Field(..., description="Assessment name")
    url: str = Field(..., description="SHL catalog URL")
    test_type: str = Field(..., description="K/A/P/W/M/O")

class ChatResponse(BaseModel):
    """POST /chat response schema."""
    reply: str = Field(..., description="Agent's reply")
    recommendations: List[AssessmentRecommendation] = Field(..., description="Suggested assessments (0-10)")
    end_of_conversation: bool = Field(..., description="Whether conversation is complete")

class HealthResponse(BaseModel):
    """GET /health response schema."""
    status: str = Field(..., description="'ok' for healthy")

# ============================================================================
# Endpoints
# ============================================================================

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint for readiness probes."""
    return HealthResponse(status="ok")

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint for assessment selection.
    
    Takes full conversation history, returns agent reply + recommendations.
    """
    try:
        # Validate input
        if not request.messages:
            raise HTTPException(status_code=400, detail="messages cannot be empty")
        
        # Enforce turn limit
        if len(request.messages) > MAX_TURNS:
            raise HTTPException(
                status_code=400,
                detail=f"Conversation exceeds maximum {MAX_TURNS} turns"
            )
        
        # Convert Pydantic models to dicts for agent
        messages = [{"role": msg.role, "content": msg.content} for msg in request.messages]
        
        # Process turn with agent
        reply_text, recommendations, end_conv = agent.process_turn(messages)
        
        # Enforce recommendation limits
        if len(recommendations) > MAX_RECOMMENDATIONS:
            recommendations = recommendations[:MAX_RECOMMENDATIONS]
        
        # Format recommendations for response
        rec_list = [
            AssessmentRecommendation(
                name=rec.name,
                url=rec.url,
                test_type=rec.test_type
            )
            for rec in recommendations
        ]
        
        # Build response
        response = ChatResponse(
            reply=reply_text,
            recommendations=rec_list,
            end_of_conversation=end_conv
        )
        
        logger.info(f"Chat response: {len(rec_list)} recommendations, end={end_conv}")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing chat: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

# ============================================================================
# Error Handlers
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

# ============================================================================
# Main Entry Point
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
