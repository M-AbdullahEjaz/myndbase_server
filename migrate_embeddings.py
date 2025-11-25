"""
Embedding Migration Script
==========================

Yeh script database ke purane documents ke liye embeddings generate karta hai.

Usage:
    python migrate_embeddings.py

Features:
- Batch processing (50 documents at a time)
- Auto delay between batches
- Progress tracking
- Error handling
"""

import requests
import time
from typing import Optional

BASE_URL = "http://127.0.0.1:8000"

def check_server():
    """Check if server running hai"""
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        return response.status_code == 200
    except:
        return False

def migrate_all_embeddings(
    batch_size: int = 50, 
    delay: int = 2,
    profile_id: Optional[str] = None,
    app_id: Optional[str] = None
):
    """
    Database ke sare documents ke liye embeddings generate karta hai
    
    Args:
        batch_size: Har batch mein kitne documents (default: 50)
        delay: Har batch ke baad kitne seconds wait (default: 2)
        profile_id: Optional - specific profile ke documents
        app_id: Optional - specific app ke documents
    """
    print("\n" + "="*60)
    print("🚀 EMBEDDING MIGRATION STARTED")
    print("="*60)
    
    # Step 1: Check if server is running
    if not check_server():
        print("❌ Error: Server is not running!")
        print("   Please start server first: python main.py")
        return
    
    print("✅ Server is running")
    
    # Step 2: Get total document count
    try:
        params = {}
        if profile_id:
            params["profile_id"] = profile_id
        if app_id:
            params["app_id"] = app_id
            
        list_response = requests.get(
            f"{BASE_URL}/profile-documents",
            params=params
        )
        
        if list_response.status_code != 200:
            print(f"❌ Error getting document count: {list_response.text}")
            return
            
        total_docs = list_response.json()["count"]
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return
    
    print(f"📊 Total documents to process: {total_docs}")
    
    if total_docs == 0:
        print("❌ No documents found!")
        return
    
    # Calculate batches needed
    batches_needed = (total_docs + batch_size - 1) // batch_size
    print(f"📦 Will process in {batches_needed} batch(es) of {batch_size} documents each")
    print(f"⏱️  Estimated time: ~{batches_needed * (delay + 5)} seconds")
    
    # Ask for confirmation
    print("\n⚠️  This will update embeddings column for all documents.")
    response = input("Continue? (y/n): ")
    if response.lower() != 'y':
        print("❌ Migration cancelled")
        return
    
    print("\n" + "-"*60)
    
    total_processed = 0
    total_failed = 0
    batch_num = 1
    
    # Step 3: Process documents in batches
    while True:
        print(f"\n⏳ Processing batch {batch_num}/{batches_needed}...")
        
        try:
            # Build request params
            params = {"limit": batch_size}
            if profile_id:
                params["profile_id"] = profile_id
            if app_id:
                params["app_id"] = app_id
            
            # Send request
            response = requests.post(
                f"{BASE_URL}/generate-embeddings-bulk",
                params=params,
                timeout=300  # 5 minute timeout for large batches
            )
            
            if response.status_code != 200:
                print(f"❌ Error in batch {batch_num}: {response.text}")
                break
            
            result = response.json()
            batch_processed = result.get("processed", 0)
            batch_failed = result.get("failed", 0)
            
            total_processed += batch_processed
            total_failed += batch_failed
            
            # Show progress
            print(f"   ✅ Processed: {batch_processed}")
            print(f"   ❌ Failed: {batch_failed}")
            print(f"   📊 Progress: {total_processed + total_failed}/{total_docs} documents")
            
            # Show failed documents details
            if batch_failed > 0 and "results" in result:
                failed_docs = [r for r in result["results"] if r["status"] == "failed"]
                print(f"   ⚠️  Failed documents:")
                for doc in failed_docs[:5]:  # Show first 5
                    print(f"      - {doc['id']}: {doc.get('reason', 'unknown')}")
                if len(failed_docs) > 5:
                    print(f"      ... and {len(failed_docs) - 5} more")
            
            # Check if we're done
            if batch_processed == 0:
                print("\n✅ All available documents processed!")
                break
            
            batch_num += 1
            
            # Wait before next batch (to avoid rate limits)
            if batch_processed > 0 and batch_num <= batches_needed:
                print(f"   ⏸️  Waiting {delay} seconds before next batch...")
                time.sleep(delay)
        
        except requests.exceptions.Timeout:
            print(f"❌ Timeout in batch {batch_num}. Batch too large or server slow.")
            break
        except Exception as e:
            print(f"❌ Error in batch {batch_num}: {str(e)}")
            break
    
    # Step 4: Show final summary
    print("\n" + "="*60)
    print("📊 MIGRATION SUMMARY")
    print("="*60)
    print(f"  ✅ Successfully processed: {total_processed}")
    print(f"  ❌ Failed: {total_failed}")
    print(f"  📈 Total attempted: {total_processed + total_failed}")
    print(f"  📦 Batches completed: {batch_num}")
    
    if total_processed > 0:
        success_rate = (total_processed / (total_processed + total_failed)) * 100
        print(f"  🎯 Success rate: {success_rate:.1f}%")
    
    print("="*60)
    print("✅ MIGRATION COMPLETED!")
    print("="*60 + "\n")

def migrate_single_document(document_id: str):
    """Single document ke liye embedding generate karta hai"""
    print(f"\n🔄 Generating embedding for document: {document_id}")
    
    if not check_server():
        print("❌ Error: Server is not running!")
        return
    
    try:
        response = requests.post(
            f"{BASE_URL}/generate-embeddings/{document_id}",
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Success!")
            print(f"   Embeddings length: {result['data']['embeddings_length']}")
            print(f"   Content preview: {result['data']['content_text']}")
        else:
            print(f"❌ Error: {response.json()}")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    print("\n" + "🔄 Embedding Migration Tool")
    print("-" * 60)
    print("Options:")
    print("  1. Migrate all documents")
    print("  2. Migrate single document by ID")
    print("  3. Migrate by profile_id")
    print("  4. Migrate by app_id")
    print("  5. Exit")
    print("-" * 60)
    
    choice = input("\nSelect option (1-5): ").strip()
    
    if choice == "1":
        # Migrate all
        batch_size = input("Batch size (default 50): ").strip()
        batch_size = int(batch_size) if batch_size else 50
        
        delay = input("Delay between batches in seconds (default 2): ").strip()
        delay = int(delay) if delay else 2
        
        migrate_all_embeddings(batch_size=batch_size, delay=delay)
        
    elif choice == "2":
        # Single document
        doc_id = input("Enter document ID: ").strip()
        if doc_id:
            migrate_single_document(doc_id)
        else:
            print("❌ Invalid document ID")
            
    elif choice == "3":
        # By profile_id
        profile_id = input("Enter profile_id: ").strip()
        if profile_id:
            batch_size = input("Batch size (default 50): ").strip()
            batch_size = int(batch_size) if batch_size else 50
            
            migrate_all_embeddings(
                batch_size=batch_size, 
                delay=2, 
                profile_id=profile_id
            )
        else:
            print("❌ Invalid profile_id")
            
    elif choice == "4":
        # By app_id
        app_id = input("Enter app_id: ").strip()
        if app_id:
            batch_size = input("Batch size (default 50): ").strip()
            batch_size = int(batch_size) if batch_size else 50
            
            migrate_all_embeddings(
                batch_size=batch_size, 
                delay=2, 
                app_id=app_id
            )
        else:
            print("❌ Invalid app_id")
            
    elif choice == "5":
        print("👋 Goodbye!")
    else:
        print("❌ Invalid choice")

