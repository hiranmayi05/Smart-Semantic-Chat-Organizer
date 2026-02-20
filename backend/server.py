from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import re
from openai import OpenAI

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client_mongo = AsyncIOMotorClient(mongo_url)
db = client_mongo[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Define Models
class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str

class Message(BaseModel):
    speaker: str
    content: str

class SemanticBlock(BaseModel):
    category: str
    theme: str
    messages: List[Message]
    keywords: List[str]

class ConversationInput(BaseModel):
    conversation: str
    use_ai: bool = True

class OrganizedConversation(BaseModel):
    blocks: List[SemanticBlock]
    method: str

# Keyword categories for simple matching
KEYWORD_CATEGORIES = {
    "Pricing Strategy": ["price", "cost", "pricing", "expensive", "cheap", "afford", "budget", "$", "dollar", "payment"],
    "Competitor Research": ["competitor", "competition", "rival", "market", "alternative", "versus", "vs", "compare"],
    "Team Building": ["team", "hire", "hiring", "employee", "staff", "colleague", "work together", "collaboration"],
    "Product Development": ["feature", "product", "development", "build", "create", "design", "improve", "enhance"],
    "Marketing": ["marketing", "campaign", "ads", "advertising", "promotion", "brand", "awareness", "social media"],
    "Customer Support": ["support", "customer", "help", "issue", "problem", "complaint", "feedback", "service"],
    "Sales": ["sales", "sell", "revenue", "deal", "client", "prospect", "lead", "conversion"],
    "Technology": ["tech", "technology", "software", "hardware", "system", "platform", "infrastructure", "api"],
    "General Discussion": []
}

def parse_conversation(text: str) -> List[Message]:
    """Parse conversation text into structured messages"""
    messages = []
    lines = text.strip().split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        
        match = re.match(r'^([^:]+):\s*(.+)$', line)
        if not match:
            match = re.match(r'^\[([^\]]+)\]\s*(.+)$', line)
        
        if match:
            speaker = match.group(1).strip()
            content = match.group(2).strip()
            messages.append(Message(speaker=speaker, content=content))
        else:
            # If no speaker pattern, treat as continuation or anonymous
            if messages:
                messages[-1].content += " " + line
            else:
                messages.append(Message(speaker="Unknown", content=line))
    
    return messages

def categorize_with_keywords(messages: List[Message]) -> List[SemanticBlock]:
    """Categorize messages using keyword matching and heuristics"""
    blocks = {}
    
    for i, msg in enumerate(messages):
        content_lower = msg.content.lower()
        matched_category = "General Discussion"
        matched_keywords = []
        
        # Find best matching category
        max_matches = 0
        for category, keywords in KEYWORD_CATEGORIES.items():
            matches = sum(1 for kw in keywords if kw in content_lower)
            if matches > max_matches:
                max_matches = matches
                matched_category = category
                matched_keywords = [kw for kw in keywords if kw in content_lower]
        
        # Add to block
        if matched_category not in blocks:
            blocks[matched_category] = {
                "messages": [],
                "keywords": set()
            }
        
        blocks[matched_category]["messages"].append(msg)
        blocks[matched_category]["keywords"].update(matched_keywords)
    
    # Convert to SemanticBlock format
    semantic_blocks = []
    for category, data in blocks.items():
        semantic_blocks.append(SemanticBlock(
            category=category,
            theme=category,
            messages=data["messages"],
            keywords=list(data["keywords"])[:5]  # Limit to 5 keywords
        ))
    
    return semantic_blocks

async def categorize_with_ai(messages: List[Message]) -> List[SemanticBlock]:
    """Categorize messages using OpenAI API"""
    try:
        # Get API key (prefer user's key)
        api_key = os.environ.get('OPENAI_API_KEY') 
        
        if not api_key:
            raise HTTPException(status_code=400, detail="No API key configured. Please add OPENAI_API_KEY to backend/.env")
        
        client = OpenAI(api_key=api_key)
        
        # Prepare conversation text
        conversation_text = "\n".join([f"{msg.speaker}: {msg.content}" for msg in messages])
        
        prompt = f"""Analyze this conversation and organize it into 4-5 semantic blocks. Each block should represent a distinct topic or theme.

For each block, provide:
1. A category name (e.g., "Pricing Strategy", "Product Development")
2. A brief theme description
3. The relevant message indices (0-indexed)
4. Key keywords (3-5 words)

Conversation:
{conversation_text}

Respond in this exact JSON format:
{{
  "blocks": [
    {{
      "category": "Category Name",
      "theme": "Brief theme description",
      "message_indices": [0, 1, 2],
      "keywords": ["keyword1", "keyword2"]
    }}
  ]
}}"""
        
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are an expert at analyzing conversations and identifying semantic themes. Always respond with valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        
        # Parse AI response
        import json
        result = json.loads(response.choices[0].message.content)
        
        # Build semantic blocks
        semantic_blocks = []
        for block_data in result["blocks"]:
            block_messages = [messages[i] for i in block_data["message_indices"] if i < len(messages)]
            if block_messages:
                semantic_blocks.append(SemanticBlock(
                    category=block_data["category"],
                    theme=block_data.get("theme", block_data["category"]),
                    messages=block_messages,
                    keywords=block_data.get("keywords", [])
                ))
        
        return semantic_blocks
    
    except Exception as e:
        logging.error(f"AI categorization failed: {str(e)}")
        # Fallback to keyword matching
        return categorize_with_keywords(messages)

# Routes
@api_router.get("/")
async def root():
    return {"message": "Chat Organizer API"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.model_dump()
    status_obj = StatusCheck(**status_dict)
    
    doc = status_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    
    _ = await db.status_checks.insert_one(doc)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    status_checks = await db.status_checks.find({}, {"_id": 0}).to_list(1000)
    
    for check in status_checks:
        if isinstance(check['timestamp'], str):
            check['timestamp'] = datetime.fromisoformat(check['timestamp'])
    
    return status_checks

@api_router.post("/organize", response_model=OrganizedConversation)
async def organize_conversation(input: ConversationInput):
    """Organize conversation into semantic blocks"""
    try:
        # Parse conversation
        messages = parse_conversation(input.conversation)
        
        if not messages:
            raise HTTPException(status_code=400, detail="No valid messages found in conversation")
        
        # Categorize using AI or keywords
        if input.use_ai:
            blocks = await categorize_with_ai(messages)
            method = "AI-Powered (OpenAI GPT-4o)"
        else:
            blocks = categorize_with_keywords(messages)
            method = "Keyword Matching"
        
        # Ensure we have at least some blocks
        if not blocks:
            # Create a default block if none found
            blocks = [SemanticBlock(
                category="General Discussion",
                theme="General conversation",
                messages=messages,
                keywords=[]
            )]
        
        return OrganizedConversation(blocks=blocks, method=method)
    
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error organizing conversation: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing conversation: {str(e)}")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client_mongo.close()