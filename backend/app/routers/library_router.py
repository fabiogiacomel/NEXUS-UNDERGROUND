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

# Base directory for docs (relative to this file)
# app/routers/library_router.py -> .../app/routers/ -> .../app/docs
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_DIR = os.path.join(BASE_DIR, "docs")
class Book(BaseModel):
    id: str
    title: str
    author: str
    description: str

# Mock Database for Books
LIBRARY_CATALOG = [
    {
        "id": "linux_manual",
        "title": "Linux Field Manual",
        "author": "Root Protocol",
        "description": "Essential commands for navigation and survival in the terminal."
    }
]

@router.get("/books", response_model=List[Book])
def get_books():
    # Start with static catalog
    catalog = list(LIBRARY_CATALOG)
    
    # Dynamically scan docs folder
    if os.path.exists(DOCS_DIR):
        for filename in os.listdir(DOCS_DIR):
            if filename.endswith(".md"):
                doc_id = filename.replace(".md", "").lower()
                catalog.append({
                    "id": doc_id,
                    "title": filename.replace(".md", "").replace("_", " ").title(),
                    "author": "Nexus Archives",
                    "description": "System Documentation and Philosophy."
                })
    
    return catalog

@router.get("/books/{book_id}/download")
def download_book(book_id: str):
    # Check if it's a dynamic doc
    doc_path = os.path.join(DOCS_DIR, f"{book_id.upper()}.md")
    is_doc = os.path.exists(doc_path)

    if book_id != "linux_manual" and not is_doc:
        raise HTTPException(status_code=404, detail="Book not found")
    
    # Ensure media directory exists
    os.makedirs("media", exist_ok=True)
    file_path = f"media/{book_id}.epub"

    # Logic for Linux Manual
    if book_id == "linux_manual":
        # Re-generate always for now to ensure content updates
        scribe = NexusEpub(
            title="Linux Field Manual",
            author="Nexus Core",
            language="en"
        )
        
        # Chapter 1: Reconnaissance (LS)
        scribe.add_chapter(
            "Chapter 1: Vision",
            """
            <h1>The Art of Seeing</h1>
            <p>In the dark, one must learn to see. The first step of any operative is Reconnaissance.</p>
            <h2>Command: ls</h2>
            <p><strong>Usage:</strong> <code>ls [options]</code></p>
            <p>Lists directory contents. It is your eyes in the filesystem.</p>
            <p><em>Try:</em> <code>ls -la</code> to see hidden truths.</p>
            """,
            is_html=True
        )
        
        # Chapter 2: Navigation (CD)
        scribe.add_chapter(
            "Chapter 2: Movement",
            """
            <h1>Walking the Grid</h1>
            <p>To remain static is to die. You must move through the nodes.</p>
            <h2>Command: cd</h2>
            <p><strong>Usage:</strong> <code>cd [directory]</code></p>
            <p>Changes the current working directory.</p>
            <p><em>Try:</em> <code>cd warehouse</code> to enter a storage unit.</p>
            """,
            is_html=True
        )
        
        # Chapter 3: Permissions (CHMOD)
        scribe.add_chapter(
            "Chapter 3: Control",
            """
            <h1>The Keys to the Kingdom</h1>
            <p>Access is not given; it is taken or granted. Understand the locks.</p>
            <h2>Command: chmod</h2>
            <p><strong>Usage:</strong> <code>chmod [permissions] [file]</code></p>
            <p>Changes file modes or Access Control Lists.</p>
            <p><em>Try:</em> <code>chmod 400 key.pem</code> to secure a private key (Read-only for owner).</p>
            """,
            is_html=True
        )
        scribe.compile(file_path)

    # Logic for Docs (Manifesto, etc)
    elif is_doc:
        # Read MD content
        with open(doc_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Create EPUB from MD
        scribe = NexusEpub(
            title=book_id.replace("_", " ").title(),
            author="Nexus Archives",
            language="pt"
        )
        
        # Simple split by headers or just one big chapter for now
        # Converting basic MD to HTML for the EPUB
        # A simple replacement for headers to verify structure
        html_content = content.replace("\n# ", "<h1>").replace("\n## ", "<h2>").replace("\n### ", "<h3>")
        # Close tags (very naive, strictly for demo. Proper MD parser would be better but keeping deps low)
        # Actually, let's just wrap lines in paragraphs if not headers.
        
        # FOR NOW: Just dump text in pre/p for readability
        formatted_html = f"<div><pre>{content}</pre></div>"
        
        # Better: Use a simple markdown parser if available or basic formatting
        # Let's try a slightly better formatting manually
        lines = content.split('\n')
        html_lines = []
        for line in lines:
            if line.startswith("# "): html_lines.append(f"<h1>{line[2:]}</h1>")
            elif line.startswith("## "): html_lines.append(f"<h2>{line[2:]}</h2>")
            elif line.startswith("### "): html_lines.append(f"<h3>{line[2:]}</h3>")
            elif line.startswith("- "): html_lines.append(f"<li>{line[2:]}</li>")
            elif line.strip() == "": html_lines.append("<br/>")
            else: html_lines.append(f"<p>{line}</p>")
            
        final_html = "".join(html_lines)
        
        scribe.add_chapter("Document", final_html, is_html=True)
        scribe.compile(file_path)

    return FileResponse(file_path, media_type='application/epub+zip', filename=f"{book_id}.epub")
