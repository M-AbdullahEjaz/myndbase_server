"""
Test script for Profile Documents API
Yeh script API ko test karne ke liye use karein
"""

import requests
import json
from uuid import uuid4

# API base URL
BASE_URL = "http://127.0.0.1:8000"

def test_root():
    """Root endpoint test"""
    print("\n" + "="*50)
    print("Testing Root Endpoint")
    print("="*50)
    
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

def test_embedding():
    """Embedding generation test"""
    print("\n" + "="*50)
    print("Testing Embedding Generation")
    print("="*50)
    
    response = requests.get(
        f"{BASE_URL}/test-embedding",
        params={"text": "Yeh ek test message hai"}
    )
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Text: {result.get('text')}")
    print(f"Embedding Length: {result.get('embedding_length')}")
    print(f"First 5 values: {result.get('first_5_values')}")

def test_create_document():
    """Naya document create karne ka test"""
    print("\n" + "="*50)
    print("Testing Document Creation")
    print("="*50)
    
    # Sample data
    data = {
        "content": {
            "text": "User profile information about software developer with 5 years experience",
            "description": "Python and JavaScript expert",
            "skills": ["Python", "FastAPI", "React", "PostgreSQL"]
        },
        "type": "profile",
        "app": "recruitment_platform",
        "metadata": {
            "source": "user_input",
            "version": "1.0"
        },
        "tags": ["developer", "backend", "fullstack"]
    }
    
    print("Sending data:")
    print(json.dumps(data, indent=2))
    
    response = requests.post(
        f"{BASE_URL}/profile-documents",
        json=data
    )
    
    print(f"\nStatus: {response.status_code}")
    print("Response:")
    print(json.dumps(response.json(), indent=2))
    
    if response.status_code == 200:
        return response.json()["data"]["id"]
    return None

def test_get_document(document_id):
    """Document fetch karne ka test"""
    print("\n" + "="*50)
    print("Testing Get Document")
    print("="*50)
    
    response = requests.get(f"{BASE_URL}/profile-documents/{document_id}")
    print(f"Status: {response.status_code}")
    print("Response:")
    print(json.dumps(response.json(), indent=2))

def test_list_documents():
    """Documents list karne ka test"""
    print("\n" + "="*50)
    print("Testing List Documents")
    print("="*50)
    
    response = requests.get(f"{BASE_URL}/profile-documents")
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Total documents: {result.get('count')}")
    print("Response:")
    print(json.dumps(result, indent=2))

def test_generate_embeddings(document_id):
    """Existing document ke liye embeddings generate karne ka test"""
    print("\n" + "="*50)
    print("Testing Generate Embeddings for Single Document")
    print("="*50)
    
    response = requests.post(f"{BASE_URL}/generate-embeddings/{document_id}")
    print(f"Status: {response.status_code}")
    print("Response:")
    print(json.dumps(response.json(), indent=2))

def test_generate_embeddings_bulk():
    """Multiple documents ke liye bulk embeddings generate karne ka test"""
    print("\n" + "="*50)
    print("Testing Bulk Embeddings Generation")
    print("="*50)
    
    response = requests.post(
        f"{BASE_URL}/generate-embeddings-bulk",
        params={"limit": 10}  # Maximum 10 documents process karein
    )
    print(f"Status: {response.status_code}")
    print("Response:")
    print(json.dumps(response.json(), indent=2))

def test_delete_document(document_id):
    """Document delete karne ka test"""
    print("\n" + "="*50)
    print("Testing Delete Document")
    print("="*50)
    
    response = requests.delete(f"{BASE_URL}/profile-documents/{document_id}")
    print(f"Status: {response.status_code}")
    print("Response:")
    print(json.dumps(response.json(), indent=2))

def run_all_tests():
    """Sare tests run karein"""
    print("\n" + "#"*50)
    print("# Profile Documents API - Complete Test Suite")
    print("#"*50)
    
    try:
        # Test 1: Root
        test_root()
        
        # Test 2: Embedding
        test_embedding()
        
        # Test 3: Create Document
        doc_id = test_create_document()
        
        if doc_id:
            # Test 4: Get specific document
            test_get_document(doc_id)
            
            # Test 5: List all documents
            test_list_documents()
            
            # Test 6: Generate embeddings for single document
            # (Useful agar pehle se document hai without embeddings)
            test_generate_embeddings(doc_id)
            
            # Test 7: Bulk embeddings generation
            # test_generate_embeddings_bulk()
            
            # Test 8: Delete document
            # Uncomment if you want to test deletion
            # test_delete_document(doc_id)
        
        print("\n" + "="*50)
        print("✅ All tests completed!")
        print("="*50)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Server not running!")
        print("Please start the server first: python main.py")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")

if __name__ == "__main__":
    run_all_tests()

