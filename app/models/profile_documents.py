from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID

class ProfileDocumentCreate(BaseModel):
    """
    Model for creating new profile documents
    content field se data extract karke embeddings generate karenge
    """
    content: Dict[str, Any]  # JSON content - yahan se text nikalenge
    profile_id: Optional[UUID] = None
    app_id: Optional[UUID] = None
    type: Optional[str] = None
    app: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    tags: Optional[List[str]] = None

class ProfileDocumentResponse(BaseModel):
    """
    Response model after document creation
    """
    id: UUID
    created_at: datetime
    profile_id: Optional[UUID]
    app_id: Optional[UUID]
    content: Dict[str, Any]
    type: Optional[str]
    app: Optional[str]
    embeddings_length: int
    metadata: Optional[Dict[str, Any]]
    tags: Optional[List[str]]