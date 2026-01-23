from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List
import os
from backend.nexus.contexts.alexandria.domain.services.nexus_epub import NexusEpub

router = APIRouter(
    prefix="/api/v1/library",
    tags=["Library"]
)

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List
import os

router = APIRouter(
    prefix="/api/v1/library",
    tags=["Library"]
)

# Volume mounted path
ALEXANDRIA_DIR = "/app/media/NexusAlexandria"

class Book(BaseModel):
    id: str
    title: str
    author: str
    description: str

@router.get("/books", response_model=List[Book])
def get_books():
    catalog = []
    
    if os.path.exists(ALEXANDRIA_DIR):
        for filename in os.listdir(ALEXANDRIA_DIR):
            if filename.endswith(".epub"):
                # Clean Filename -> Title
                # "DEV2026_NexusAlexandria.epub" -> "DEV2026 NexusAlexandria"
                clean_name = filename.replace(".epub", "").replace("_", " ").title()
                
                # Basic Metadata derivation
                book_id = filename.replace(".epub", "")
                
                catalog.append({
                    "id": book_id,
                    "title": clean_name,
                    "author": "Nexus Archives", # Could parse from epub metadata later if needed
                    "description": "Encrypted Archive Document."
                })
    else:
        # Fallback if directory not created yet (though used should have it)
        print(f"[WARN] Alexandria Directory missing: {ALEXANDRIA_DIR}")

    return catalog

@router.get("/books/{book_id}/download")
def download_book(book_id: str):
    # Sanitize inputs strictly to avoid path traversal logic issues, though .replace is decent start
    safe_id = book_id.replace("/", "").replace("..", "") 
    file_path = os.path.join(ALEXANDRIA_DIR, f"{safe_id}.epub")
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Book artifact not found in Archives.")
        
    return FileResponse(
        file_path, 
        media_type='application/epub+zip', 
        filename=f"{safe_id}.epub"
    )
