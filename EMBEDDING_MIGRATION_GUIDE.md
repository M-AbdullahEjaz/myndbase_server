# 🔄 Embedding Migration Guide

## Purpose - Kis Liye Hai?

Agar aapke database mein **purana data already hai** aur usme **embeddings nahi hain**, to yeh endpoints use karein:

1. ✅ Content column se data uthayega
2. ✅ Embedding generate karega
3. ✅ Embeddings column mein save karega

---

## 📍 New Endpoints

### 1. **Single Document ke liye Embeddings Generate**

**POST** `/generate-embeddings/{document_id}`

Ek specific document ke liye embedding generate karta hai.

#### Request:
```bash
# Python
import requests

document_id = "your-document-uuid"
response = requests.post(
    f"http://127.0.0.1:8000/generate-embeddings/{document_id}"
)
print(response.json())
```

```bash
# cURL
curl -X POST http://127.0.0.1:8000/generate-embeddings/your-document-uuid
```

#### Response:
```json
{
  "success": true,
  "message": "Embeddings successfully generated and updated!",
  "data": {
    "document_id": "550e8400-e29b-41d4-a716-446655440000",
    "content_text": "First 100 characters of extracted text...",
    "embeddings_length": 384,
    "updated_at": "2025-11-25T10:45:00Z"
  }
}
```

#### Error Cases:
- **404:** Document ID not found
- **400:** Content empty hai ya text extract nahi hua
- **500:** Server error

---

### 2. **Bulk Documents ke liye Embeddings Generate**

**POST** `/generate-embeddings-bulk`

Multiple documents ke liye ek saath embeddings generate karta hai.

#### Parameters:
- `profile_id` (optional) - Specific profile ke documents
- `app_id` (optional) - Specific app ke documents  
- `limit` (optional, default=100) - Maximum kitne documents process karein

#### Request:
```bash
# Python - Sare documents process karo
import requests

response = requests.post(
    "http://127.0.0.1:8000/generate-embeddings-bulk",
    params={"limit": 50}
)
print(response.json())
```

```bash
# Python - Specific profile ke documents
response = requests.post(
    "http://127.0.0.1:8000/generate-embeddings-bulk",
    params={
        "profile_id": "your-profile-uuid",
        "limit": 100
    }
)
```

```bash
# cURL
curl -X POST "http://127.0.0.1:8000/generate-embeddings-bulk?limit=50"
```

#### Response:
```json
{
  "success": true,
  "message": "45 documents processed successfully",
  "total_documents": 50,
  "processed": 45,
  "failed": 5,
  "results": [
    {
      "id": "uuid-1",
      "status": "success",
      "embeddings_length": 384
    },
    {
      "id": "uuid-2",
      "status": "failed",
      "reason": "content empty"
    }
  ]
}
```

---

## 🎯 Use Cases

### Case 1: Purana Single Document Update Karna

```python
import requests

# Example: Ek specific document ke liye embedding generate
doc_id = "550e8400-e29b-41d4-a716-446655440000"

response = requests.post(
    f"http://127.0.0.1:8000/generate-embeddings/{doc_id}"
)

if response.json()["success"]:
    print("✅ Embedding successfully added!")
else:
    print("❌ Error:", response.json())
```

---

### Case 2: Sare Purane Documents Update Karna

```python
import requests

# Step 1: Pehle check karo kitne documents hain
list_response = requests.get("http://127.0.0.1:8000/profile-documents")
total = list_response.json()["count"]
print(f"Total documents: {total}")

# Step 2: Bulk mein embeddings generate karo
response = requests.post(
    "http://127.0.0.1:8000/generate-embeddings-bulk",
    params={"limit": 100}  # 100 at a time
)

result = response.json()
print(f"✅ Processed: {result['processed']}")
print(f"❌ Failed: {result['failed']}")
```

---

### Case 3: Specific Profile ke Documents Update Karna

```python
import requests

profile_id = "your-profile-uuid"

response = requests.post(
    "http://127.0.0.1:8000/generate-embeddings-bulk",
    params={
        "profile_id": profile_id,
        "limit": 50
    }
)

print(response.json())
```

---

## 🔄 Complete Migration Script

Database ke **sare documents** ke liye embeddings generate karne ke liye:

```python
import requests
import time

BASE_URL = "http://127.0.0.1:8000"

def migrate_all_embeddings(batch_size=50, delay=2):
    """
    Database ke sare documents ke liye embeddings generate karta hai
    batch_size: Har batch mein kitne documents (default: 50)
    delay: Har batch ke baad kitne seconds wait (default: 2)
    """
    print("🚀 Starting embedding migration...")
    
    # Check total documents
    list_response = requests.get(f"{BASE_URL}/profile-documents")
    total_docs = list_response.json()["count"]
    print(f"📊 Total documents to process: {total_docs}")
    
    if total_docs == 0:
        print("❌ No documents found!")
        return
    
    # Calculate batches needed
    batches_needed = (total_docs + batch_size - 1) // batch_size
    print(f"📦 Will process in {batches_needed} batch(es)")
    
    total_processed = 0
    total_failed = 0
    
    # Process all documents
    batch_num = 1
    while True:
        print(f"\n⏳ Processing batch {batch_num}...")
        
        response = requests.post(
            f"{BASE_URL}/generate-embeddings-bulk",
            params={"limit": batch_size}
        )
        
        if response.status_code != 200:
            print(f"❌ Error in batch {batch_num}: {response.text}")
            break
        
        result = response.json()
        batch_processed = result.get("processed", 0)
        batch_failed = result.get("failed", 0)
        
        total_processed += batch_processed
        total_failed += batch_failed
        
        print(f"✅ Batch {batch_num}: {batch_processed} processed, {batch_failed} failed")
        
        # Check if we're done
        if batch_processed == 0:
            print("\n✅ All documents processed!")
            break
        
        batch_num += 1
        
        # Wait before next batch (to avoid rate limits)
        if batch_processed > 0:
            print(f"⏸️  Waiting {delay} seconds before next batch...")
            time.sleep(delay)
    
    print("\n" + "="*50)
    print("📊 Migration Summary:")
    print(f"  ✅ Successfully processed: {total_processed}")
    print(f"  ❌ Failed: {total_failed}")
    print(f"  📈 Total: {total_processed + total_failed}")
    print("="*50)

if __name__ == "__main__":
    # Run migration
    migrate_all_embeddings(batch_size=50, delay=2)
```

**Usage:**
```bash
python migrate_embeddings.py
```

---

## ⚠️ Important Notes

### 1. **Rate Limiting**
- Bulk processing mein delay add karein
- Zyada documents hain to batches mein process karein
- Groq API ki rate limits ka khyal rakhein

### 2. **Content Structure**
Endpoint automatically yeh fields check karta hai (priority order):
1. `content.text`
2. `content.description`
3. `content.content`
4. All values combined

### 3. **Error Handling**
- Agar kisi document ka content empty hai, skip ho jayega
- Failed documents ka reason response mein milega
- Process continue rahegi even if some fail

### 4. **Database Updates**
- Sirf `embeddings` column update hoga
- Baki sab data unchanged rahega
- `updated_at` timestamp automatically set hoga

---

## 🧪 Testing

### Test Single Document:
```bash
# Server start karo
python main.py

# Dusri terminal mein
python -c "
import requests
doc_id = 'your-document-id'
r = requests.post(f'http://127.0.0.1:8000/generate-embeddings/{doc_id}')
print(r.json())
"
```

### Test Bulk Processing:
```bash
python -c "
import requests
r = requests.post('http://127.0.0.1:8000/generate-embeddings-bulk?limit=10')
print(r.json())
"
```

---

## 📝 Workflow Diagram

```
Existing Database Records
    ↓
GET records with content but no embeddings
    ↓
For each record:
    ↓
Extract text from content (JSON)
    ↓
Generate embedding via Groq API
    ↓
UPDATE embeddings column
    ↓
Return success/failure status
```

---

## 🎉 Complete!

Ab aap easily purane data ke liye embeddings generate kar sakte hain!

**Questions?** Check `/docs` for interactive API testing.

