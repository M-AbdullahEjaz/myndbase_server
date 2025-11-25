from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
from uuid import UUID

class ProfileDocumentDB(BaseModel):
    """
    Database schema for profile_documents table
    """
    id: UUID
    created_at: datetime
    profile_id: Optional[UUID] = None
    updated_at: Optional[datetime] = None
    is_deleted: bool = False
    content: Dict[str, Any]  # JSON content
    type: Optional[str] = None
    app: Optional[str] = None
    embeddings: List[float]  # Vector embeddings
    metadata: Optional[Dict[str, Any]] = None
    tags: Optional[List[str]] = None
    app_id: Optional[UUID] = None