import os
from groq import Groq
import numpy as np
from dotenv import load_dotenv

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

client = Groq(api_key=GROQ_API_KEY)

def get_embedding_from_text(text: str) -> list:
    """
    Simulate embeddings using Groq completion
    """
    try:
        # Use Groq to generate a semantic representation
        completion = client.chat.completions.create(
            model="llama3-8b-8192",  # Better model for this task
            messages=[{
                "role": "user", 
                "content": f"Convert this text to a semantic representation for vector search: {text}"
            }],
            temperature=0.1,
            max_tokens=50
        )
        
        # Convert the response to a simple embedding-like vector
        response_text = completion.choices[0].message.content
        
        # Create a simple hash-based embedding (for demo)
        # In production, use proper embedding models
        embedding = [ord(char) / 1000.0 for char in response_text[:384]]
        
        # Pad if necessary
        while len(embedding) < 384:
            embedding.append(0.0)
            
        return embedding[:384]  # Ensure 384 dimensions
        
    except Exception as e:
        # Fallback to simple embedding
        return [ord(char) / 1000.0 for char in text[:384]] + [0.0] * (384 - min(len(text), 384))