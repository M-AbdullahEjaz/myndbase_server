# 📚 Profile Documents API - Usage Guide

## 🚀 Quick Start

### 1. Environment Setup

`.env` file mein credentials add karein:

```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_supabase_anon_key
GROQ_API_KEY=your_groq_api_key
```

### 2. Server Start

```bash
python main.py
```

Server `http://127.0.0.1:8000` par run hoga.

---

## 📍 API Endpoints

### 1. **Root Endpoint** (Health Check)

**GET** `/`

```bash
curl http://127.0.0.1:8000/
```

**Response:**
```json
{
  "message": "Profile Documents API - Connected to Supabase"
}
```

---

### 2. **Create Profile Document** ✨

**POST** `/profile-documents`

**Request Body:**
```json
{
  "content": {
    "text": "User ka main text content",
    "description": "Additional description",
    "skills": ["Python", "FastAPI"]
  },
  "type": "profile",
  "app": "my_application",
  "profile_id": "uuid-here-optional",
  "app_id": "uuid-here-optional",
  "metadata": {
    "source": "user_input",
    "version": "1.0"
  },
  "tags": ["developer", "backend"]
}
```

**Key Points:**
- ✅ `content` field **required** hai (JSON format)
- ✅ Content se automatically text extract hota hai
- ✅ Text se embedding generate hoti hai
- ✅ Embedding `embeddings` column mein store hoti hai

**Python Example:**
```python
import requests

data = {
    "content": {
        "text": "Software engineer with 5 years experience in Python",
        "skills": ["Python", "FastAPI", "PostgreSQL"]
    },
    "type": "profile",
    "app": "recruitment_app"
}

response = requests.post(
    "http://127.0.0.1:8000/profile-documents",
    json=data
)

print(response.json())
```

**Success Response:**
```json
{
  "success": true,
  "message": "Profile document successfully created!",
  "data": {
    "id": "uuid-of-document",
    "created_at": "2025-11-25T10:30:00Z",
    "profile_id": "uuid-or-null",
    "app_id": "uuid-or-null",
    "type": "profile",
    "app": "recruitment_app",
    "content": {...},
    "embeddings_length": 384,
    "metadata": {...},
    "tags": [...]
  }
}
```

---

### 3. **Get Single Document**

**GET** `/profile-documents/{document_id}`

```bash
curl http://127.0.0.1:8000/profile-documents/your-uuid-here
```

**Response:**
```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "created_at": "timestamp",
    "content": {...},
    "embeddings": [0.123, 0.456, ...],
    "type": "profile",
    "app": "app_name",
    "metadata": {...},
    "tags": [...],
    "is_deleted": false
  }
}
```

---

### 4. **List All Documents** (with Filters)

**GET** `/profile-documents?profile_id=uuid&app_id=uuid`

```bash
# Sare documents
curl http://127.0.0.1:8000/profile-documents

# Specific profile ke documents
curl "http://127.0.0.1:8000/profile-documents?profile_id=your-uuid"

# Specific app ke documents
curl "http://127.0.0.1:8000/profile-documents?app_id=your-uuid"
```

**Response:**
```json
{
  "success": true,
  "count": 5,
  "data": [
    {...},
    {...}
  ]
}
```

---

### 5. **Delete Document** (Soft Delete)

**DELETE** `/profile-documents/{document_id}`

```bash
curl -X DELETE http://127.0.0.1:8000/profile-documents/your-uuid
```

**Response:**
```json
{
  "success": true,
  "message": "Document deleted successfully"
}
```

**Note:** Yeh soft delete hai - document permanently delete nahi hota, sirf `is_deleted = true` ho jata hai.

---

### 6. **Test Embedding Generation**

**GET** `/test-embedding?text=your_text`

```bash
curl "http://127.0.0.1:8000/test-embedding?text=Hello%20World"
```

**Response:**
```json
{
  "success": true,
  "text": "Hello World",
  "embedding_length": 384,
  "first_5_values": [0.072, 0.101, 0.108, 0.108, 0.111],
  "last_5_values": [0.0, 0.0, 0.0, 0.0, 0.0]
}
```

---

## 🎯 Content Field Structure

API automatically content se text extract karta hai yeh priority order mein:

1. `content.text` - Agar yeh field hai
2. `content.description` - Agar text nahi hai
3. `content.content` - Agar description nahi hai
4. **All values combined** - Agar koi specific field nahi mila

**Examples:**

```json
// Option 1: Simple text
{
  "content": {
    "text": "Main content yahan"
  }
}

// Option 2: Description-based
{
  "content": {
    "description": "User profile description",
    "name": "John Doe",
    "age": 30
  }
}

// Option 3: Nested content
{
  "content": {
    "profile": {
      "bio": "Software developer",
      "skills": ["Python", "FastAPI"]
    }
  }
}
```

---

## 📊 Database Table Structure

```sql
CREATE TABLE public.profile_documents (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  profile_id UUID REFERENCES profile(id) ON DELETE CASCADE,
  updated_at TIMESTAMP WITH TIME ZONE,
  is_deleted BOOLEAN DEFAULT false,
  content JSON,
  type TEXT,
  app TEXT,
  embeddings VECTOR,  -- pgvector type
  metadata JSON,
  tags JSON,
  app_id UUID REFERENCES app(id) ON DELETE CASCADE
);
```

---

## 🧪 Testing

### Method 1: Using test script

```bash
python test_api.py
```

### Method 2: Using Swagger UI

Open in browser: `http://127.0.0.1:8000/docs`

### Method 3: Using curl

```bash
# Create document
curl -X POST http://127.0.0.1:8000/profile-documents \
  -H "Content-Type: application/json" \
  -d '{
    "content": {
      "text": "Test profile document"
    },
    "type": "test",
    "app": "test_app"
  }'
```

---

## ⚡ Data Flow

```
User Request (JSON content)
    ↓
FastAPI Endpoint
    ↓
Extract text from content.text (or content.description, etc)
    ↓
Generate embeddings via Groq API
    ↓
Store in Supabase:
  - content → as JSON
  - embeddings → as VECTOR
    ↓
Return success response
```

---

## 🔍 Important Notes

1. **Content field required hai** - Empty content allowed nahi hai
2. **Embeddings automatically generate hoti hain** - Manual embeddings pass karne ki zarurat nahi
3. **Soft delete** - Deleted documents `is_deleted=true` hote hain
4. **Foreign keys** - `profile_id` aur `app_id` references valid hone chahiye
5. **Vector search** - Future mein similarity search implement kar sakte hain

---

## 🐛 Troubleshooting

### Error: "Connection failed"
- Check `.env` file mein credentials
- Verify Supabase project active hai

### Error: "Content mein koi text nahi mila"
- Content field properly formatted hai?
- Kam se kam ek text value hai?

### Error: "Foreign key constraint failed"
- `profile_id` ya `app_id` database mein exist karte hain?
- NULL values allowed hain agar required nahi

---

## 📝 Example Use Cases

### 1. User Profile Storage
```python
{
  "content": {
    "text": "Experienced Python developer with AI/ML expertise",
    "name": "Ahmed Khan",
    "experience_years": 5,
    "location": "Karachi"
  },
  "type": "user_profile",
  "app": "job_portal"
}
```

### 2. Document Management
```python
{
  "content": {
    "text": "Project documentation for FastAPI application",
    "sections": ["Setup", "API", "Deployment"]
  },
  "type": "documentation",
  "app": "project_manager",
  "tags": ["technical", "api", "guide"]
}
```

### 3. Chatbot Memory
```python
{
  "content": {
    "text": "User likes Python programming and FastAPI framework",
    "context": "conversation_history"
  },
  "type": "memory",
  "app": "chatbot",
  "metadata": {
    "conversation_id": "123",
    "timestamp": "2025-11-25"
  }
}
```

---

## 🎉 Done!

Ab aapka API fully ready hai naye table structure ke saath!

Questions? Check `/docs` endpoint for interactive API documentation.

