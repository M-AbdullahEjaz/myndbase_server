from fastapi import FastAPI, Depends, HTTPException
from db import get_db, SupabaseSession
from .embeddings import get_embedding_from_text
from app.models.profile_documents import ProfileDocumentCreate, ProfileDocumentResponse
import json
from typing import Dict, Any

app = FastAPI(
    title="Profile Documents API",
    description="API for storing profile documents with AI embeddings",
    version="2.0.0"
)

@app.get("/")
async def root():
    return {"message": "Profile Documents API - Connected to Supabase"}

def extract_text_from_content(content: Dict[str, Any]) -> str:
    """
    Content JSON se text extract karta hai embedding generation ke liye
    """
    # Agar content mein 'text' field hai to use karo
    if isinstance(content, dict):
        if 'text' in content:
            return str(content['text'])
        elif 'description' in content:
            return str(content['description'])
        elif 'content' in content:
            return str(content['content'])
        else:
            # Sare values ko combine kar do
            return ' '.join(str(v) for v in content.values() if v)
    
    # Fallback: pure content ko string bana do
    return str(content)

@app.post("/profile-documents", response_model=Dict[str, Any])
async def create_profile_document(
    document: ProfileDocumentCreate,
    db: SupabaseSession = Depends(get_db)
):
    """
    Naya profile document create karta hai
    - content se text extract karta hai
    - embedding generate karta hai
    - embeddings column mein store karta hai
    """
    try:
        # Step 1: Content se text extract karo
        text_for_embedding = extract_text_from_content(document.content)
        
        if not text_for_embedding.strip():
            raise HTTPException(
                status_code=400, 
                detail="Content mein koi text nahi mila. Please valid content provide karein."
            )
        
        # Step 2: Text se embedding generate karo
        embedding = get_embedding_from_text(text_for_embedding)
        
        # Step 3: Database ke liye data prepare karo
        data = {
            "content": document.content,  # JSON as-is store hoga
            "embeddings": embedding,  # Generated vector
            "type": document.type,
            "app": document.app,
            "metadata": document.metadata,
            "tags": document.tags,
        }
        
        # Optional fields - agar provided hain to include karo
        if document.profile_id:
            data["profile_id"] = str(document.profile_id)
        if document.app_id:
            data["app_id"] = str(document.app_id)
        
        # Step 4: Supabase mein insert karo
        response = db.insert("profile_documents", data)
        
        if response.data and len(response.data) > 0:
            result = response.data[0]
            return {
                "success": True,
                "message": "Profile document successfully created!",
                "data": {
                    "id": result.get('id'),
                    "created_at": result.get('created_at'),
                    "profile_id": result.get('profile_id'),
                    "app_id": result.get('app_id'),
                    "type": result.get('type'),
                    "app": result.get('app'),
                    "content": result.get('content'),
                    "embeddings_length": len(embedding),
                    "metadata": result.get('metadata'),
                    "tags": result.get('tags')
                }
            }
        else:
            raise HTTPException(
                status_code=500, 
                detail="Database mein insert failed. Response empty hai."
            )
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Error occurred: {str(e)}"
        )

@app.get("/profile-documents/{document_id}")
async def get_profile_document(
    document_id: str,
    db: SupabaseSession = Depends(get_db)
):
    """
    Document ID se specific document fetch karta hai
    """
    try:
        response = db.select(
            "profile_documents", 
            columns="*",
            filters={"id": document_id, "is_deleted": False}
        )
        
        if response.data and len(response.data) > 0:
            return {
                "success": True,
                "data": response.data[0]
            }
        else:
            raise HTTPException(status_code=404, detail="Document not found")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/profile-documents")
async def list_profile_documents(
    profile_id: str = None,
    app_id: str = None,
    db: SupabaseSession = Depends(get_db)
):
    """
    Profile documents ki list fetch karta hai (filters ke saath)
    """
    try:
        filters = {"is_deleted": False}
        if profile_id:
            filters["profile_id"] = profile_id
        if app_id:
            filters["app_id"] = app_id
            
        response = db.select("profile_documents", columns="*", filters=filters)
        
        return {
            "success": True,
            "count": len(response.data) if response.data else 0,
            "data": response.data or []
        }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/profile-documents/{document_id}")
async def delete_profile_document(
    document_id: str,
    db: SupabaseSession = Depends(get_db)
):
    """
    Document ko soft delete karta hai (is_deleted = true)
    """
    try:
        response = db.update(
            "profile_documents",
            data={"is_deleted": True},
            filters={"id": document_id}
        )
        
        if response.data:
            return {
                "success": True,
                "message": "Document deleted successfully"
            }
        else:
            raise HTTPException(status_code=404, detail="Document not found")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate-embeddings/{document_id}")
async def generate_embeddings_for_document(
    document_id: str,
    db: SupabaseSession = Depends(get_db)
):
    """
    Existing document ke liye embeddings generate karta hai
    - Content column se data uthata hai
    - Embedding generate karta hai
    - Embeddings column mein update karta hai
    """
    try:
        # Step 1: Document fetch karo by ID
        response = db.select(
            "profile_documents",
            columns="*",
            filters={"id": document_id, "is_deleted": False}
        )
        
        if not response.data or len(response.data) == 0:
            raise HTTPException(
                status_code=404, 
                detail=f"Document ID {document_id} not found"
            )
        
        document = response.data[0]
        content = document.get('content')
        
        if not content:
            raise HTTPException(
                status_code=400,
                detail="Document mein content field empty hai"
            )
        
        # Step 2: Content se text extract karo
        text_for_embedding = extract_text_from_content(content)
        
        if not text_for_embedding.strip():
            raise HTTPException(
                status_code=400,
                detail="Content se koi valid text extract nahi ho saka"
            )
        
        # Step 3: Embedding generate karo
        embedding = get_embedding_from_text(text_for_embedding)
        
        # Step 4: Database mein embeddings update karo
        update_response = db.update(
            "profile_documents",
            data={"embeddings": embedding},
            filters={"id": document_id}
        )
        
        if update_response.data:
            return {
                "success": True,
                "message": "Embeddings successfully generated and updated!",
                "data": {
                    "document_id": document_id,
                    "content_text": text_for_embedding[:100] + "...",  # First 100 chars
                    "embeddings_length": len(embedding),
                    "updated_at": update_response.data[0].get('updated_at')
                }
            }
        else:
            raise HTTPException(
                status_code=500,
                detail="Embeddings generate hui lekin update failed"
            )
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error: {str(e)}"
        )

@app.post("/generate-embeddings-bulk")
async def generate_embeddings_bulk(
    profile_id: str = None,
    app_id: str = None,
    limit: int = 100,
    db: SupabaseSession = Depends(get_db)
):
    """
    Multiple documents ke liye bulk embeddings generate karta hai
    - Sare documents ya filtered documents process karta hai
    - Har document ke content se embedding generate karta hai
    - Batch mein update karta hai
    """
    try:
        # Step 1: Documents fetch karo (jo is_deleted = false hain)
        filters = {"is_deleted": False}
        if profile_id:
            filters["profile_id"] = profile_id
        if app_id:
            filters["app_id"] = app_id
            
        response = db.select("profile_documents", columns="*", filters=filters)
        
        if not response.data:
            return {
                "success": True,
                "message": "Koi document nahi mila",
                "processed": 0,
                "failed": 0
            }
        
        documents = response.data[:limit]  # Limit apply karo
        
        processed = 0
        failed = 0
        results = []
        
        # Step 2: Har document ke liye embedding generate karo
        for doc in documents:
            try:
                doc_id = doc.get('id')
                content = doc.get('content')
                
                if not content:
                    failed += 1
                    results.append({
                        "id": doc_id,
                        "status": "failed",
                        "reason": "content empty"
                    })
                    continue
                
                # Text extract karo
                text_for_embedding = extract_text_from_content(content)
                
                if not text_for_embedding.strip():
                    failed += 1
                    results.append({
                        "id": doc_id,
                        "status": "failed",
                        "reason": "no text extracted"
                    })
                    continue
                
                # Embedding generate karo
                embedding = get_embedding_from_text(text_for_embedding)
                
                # Update karo
                update_response = db.update(
                    "profile_documents",
                    data={"embeddings": embedding},
                    filters={"id": doc_id}
                )
                
                if update_response.data:
                    processed += 1
                    results.append({
                        "id": doc_id,
                        "status": "success",
                        "embeddings_length": len(embedding)
                    })
                else:
                    failed += 1
                    results.append({
                        "id": doc_id,
                        "status": "failed",
                        "reason": "update failed"
                    })
                    
            except Exception as e:
                failed += 1
                results.append({
                    "id": doc.get('id'),
                    "status": "failed",
                    "reason": str(e)
                })
        
        return {
            "success": True,
            "message": f"{processed} documents processed successfully",
            "total_documents": len(documents),
            "processed": processed,
            "failed": failed,
            "results": results
        }
            
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Bulk processing error: {str(e)}"
        )

@app.get("/test-embedding")
async def test_embedding(text: str = "Hello world"):
    """
    Embedding generation test karne ke liye
    """
    try:
        embedding = get_embedding_from_text(text)
        return {
            "success": True,
            "text": text,
            "embedding_length": len(embedding),
            "first_5_values": embedding[:5],
            "last_5_values": embedding[-5:]
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }