# Individual Assignment 1 Report. Vako Khvedelidze

## 1. Introduction
This report documents the design and implementation of a Simple Notes App that supports CRUD operations and a complete version history with restore functionality. The app is self-contained, runs locally, and uses Python FastAPI for the backend with a lightweight HTML/CSS/JavaScript frontend and JSON file storage.

## 2. Objective and Scope
- Objective: Deliver a functional, minimal app suitable for future DevOps pipeline design.
- Use case: Personal note-taking with version control.
- Platform: Web app served by FastAPI, accessible via browser.
- Target users: Individual users managing personal notes locally.

## 2.1 Stakeholders
- Primary Stakeholder: Individual end-users who need to manage personal notes locally.
- Secondary Stakeholders: Future DevOps engineers who will build CI/CD pipelines around this app.

## 2.2 SMART Goals
- Goal 1 (Release): Deliver a functional MVP including CRUD, persistence, and versioning, as verified by manual tests and `test_app.py`. (Specific, Measurable, Achievable, Relevant, Time-bound)
- Goal 2 (Quality): Achieve green tests for core functionalities with no critical runtime errors.

## 3. Chosen SDLC Model
Model: Agile (lightweight, iterative)
- Rapid prototyping to quickly deliver working features.
- Feature-driven iterations.

How Agile was applied:
- Iterative phases delivering CRUD, persistence, versioning, and UI.
- Documentation maintained alongside code.

## 4. Requirements
### 4.1 Functional Requirements
- Note Management: Create, read, update, delete notes.
- Version Control: Automatic versioning on updates; list versions; restore any version.
- User Interface: Simple web UI; immediate updates; confirmation for destructive actions.

### 4.2 Non-Functional Requirements
- Performance: Responsive UI; efficient JSON I/O for local use.
- Usability: Minimal, intuitive interface; clear and user friendly errors.
- Reliability: Persistent storage across restarts. 
- Maintainability: Readable code; separation of concerns; documented endpoints.

### 4.3 Assumptions and Constraints
- Assumptions: Single-user local usage, modest data volume, no authentication required for Assignment 1.
- Constraints: Must run locally without external DB. 

## 5. System Design
### 5.1 Architecture Overview
Three-tier architecture:
- Presentation: HTML/CSS/JavaScript (vanilla) in `templates/` and `static/`.
- Logic: FastAPI app in `main.py` with Pydantic models and REST endpoints.
- Data Layer: JSON file (`notes_data.json`) storing notes and versions.

### 5.2 Architecture Diagram
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   Data Layer    │
│   (HTML/CSS/JS) │◄──►│   (FastAPI)     │◄──►│   (JSON Files)  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### 5.3 Data Model
- Note: `id`, `title`, `content`, `created_at`, `updated_at`, `version`.
- NoteVersion: `id`, `note_id`, `title`, `content`, `version`, `created_at`.

Data integrity considerations:
- Every update increments `version` and writes a `NoteVersion` snapshot.
- Restoring creates a new version using the selected snapshot (append-only history).
- Deleting a note removes all of its associated versions to avoid orphaned data.

### 5.4 API Design (REST)
- GET `/api/notes/` — List notes
- POST `/api/notes/` — Create note
- GET `/api/notes/{id}` — Get note
- PUT `/api/notes/{id}` — Update note (creates new version)
- DELETE `/api/notes/{id}` — Delete note (and all of its versions)
- GET `/api/notes/{id}/versions` — List versions for a note
- POST `/api/notes/{id}/restore/{version_id}` — Restore a version (creates new version)

These endpoints are implemented in `main.py` and documented via FastAPI’s auto-generated docs at `/docs`.

 ### 5.5 Software Design Patterns
 - Facade: The FastAPI REST layer acts as a simplified interface over the underlying data/storage subsystem. Endpoints expose a small, clear set of operations (CRUD, list versions, restore) while hiding JSON persistence details and version bookkeeping.
   - Pros:
     - Shields the frontend from storage complexity and version bookkeeping
     - Reduces coupling, clients depend only on stable HTTP contracts
     - Improves readability and maintainability of the overall system
     - Makes it easier to evolve internals ( migrate JSON to Database) without UI changes
   - Cons:
     - Risk of becoming a “god interface” if too many responsibilities accumulate
     - Can hide advanced capabilities of subsystems unless explicitly exposed
     - Adds another layer, which may introduce minor overhead


## 6. Implementation
### 6.1 Technology Stack
- Backend: Python FastAPI, Pydantic, Uvicorn
- Frontend: HTML/CSS/JavaScript (no frameworks)
- Storage: JSON file (`notes_data.json`)

### 6.2 Development Approach and Iterations
- Phase 1:  Core CRUD operations with validation and basic error handling.
- Phase 2: JSON persistence
- Phase 3:Versioning system (history tracking + restore endpoint/UI action).
- Phase 4: Frontend UI and UX refinements (real-time updates, confirmations, usability adjustments).
- Phase 5: Integration and manual testing
- Phase 6: README updates and small refactors for clarity

### 6.3 Key Components
- `main.py`: FastAPI app, Pydantic models, data loading/saving, endpoints.
- `templates/index.html`: UI structure.
- `static/style.css` and `static/script.js`: Styling and client logic.
- `notes_data.json`: Persistent data store.
- `test_app.py`: Basic tests for critical flows.

## 7. Testing Strategy and Results
- Unit/API Testing: Endpoint behavior. `test_app.py`.
- Integration Testing: Full user workflows via browser.
- Manual Testing: Cross-browser check for core flows.
- Quality Assurance: Input validation via Pydantic, error handling for not-found and mismatched version restores, performance acceptable for local JSON storage.

## 8. Alignment with Assignment Requirements
- Core features: CRUD, Persistent storage (JSON), REST API.
- Additional feature: Version history with restore.
- Version control: https://github.com/Vkhvedelidze/Notes-App-with-Versioning .

## 8.1 Deployment Strategy For Future Improvements And Git Commit Summary

## Deployment Strategy
- Local development: Run with `python run.py` or `python main.py` (Uvicorn server).
- Production-ready path: Containerize with Docker, add health checks, environment configs, and persist data volume or migrate to a database, deploy to cloud.
- Documentation: README provides setup/usage/testing.

## Risks and Mitigations
- Data corruption (JSON file): Use atomic writes, add backups or migrate to SQLite/PostgreSQL.
- Concurrent writes: Adopt a database with transactions, add simple file-locking locally.
- No authentication: Scope limited to local single user; add auth in future iterations.
- Large datasets: Pagination/search, migrate storage to a database for scalability.

## Commit History Summary 
- Initial setup: FastAPI app with basic CRUD — Implementation Phase (foundation of API and models)
- Add frontend — Implementation Phase (UI layer added to support user experience)
- Testing and run file to make it easier to run the application 
- Add README — Documentation (usage instructions)
- Fixed test file and updated requirements.txt so that all the libraries are compatible with each other — Testing/Maintenance (stabilizes environment and test reliability)
- Improved UI and final README file — Implementation/Documentation (UI polish and final usage docs)


## 9. Setup and Usage
1. `pip install -r requirements.txt`
2. `python run.py` 
3. Open `http://localhost:8000`.

## 10. Challenges Faced
- Dependency compatibility: aligning FastAPI, Starlette, and testing libraries required pinning versions and updating `requirements.txt` to avoid runtime/import errors.
- JSON storage trade-offs: ensuring atomic writes and avoiding partial file corruption, recognized limitations for concurrent writes and large datasets.
- Frontend experience gap: initial lack of HTML/CSS/JS experience increased effort, mitigated with incremental UI development and simplifying interactions.
- Test stability: creating reliable tests against a mutable JSON datastore required careful setup/teardown to prevent state bleed between tests.

## 11. Future Improvements
- User authentication, team sharing, real-time collaboration.
- Advanced search/filtering.
- Database-backed storage.
- backups/snapshots.
- Containerization and cloud deployment.

## 12. Conclusion
 Notes App has a FastAPI backend, a minimal web UI, persistent JSON storage, and an advanced versioning capability with version control and restore capability. The system follows an Agile, feature-focused SDLC, includes meaningful commits and tests, and provides clear documentation. 

## 13. AI Usage Disclosure
- Assistance was used to create the UI. I used AI to generate HTML/CSS/JS files as I never had the experiece with web deveelopment. I also used it to review my code while implementing REST API. I also used AI to format my README file to generate ARchiteccture diagram and make it align with the project. All code was reviewed for understanding and adapted to the project’s specifics.

## 14. Meaningful Code
- `main.py`
``` python
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List, Optional
import json
import os
from datetime import datetime
import uuid

app = FastAPI(title="Notes App with Versioning", version="1.0.0")


app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

class NoteCreate(BaseModel):
    title: str
    content: str

class NoteUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None

class Note(BaseModel):
    id: str
    title: str
    content: str
    created_at: str
    updated_at: str
    version: int

class NoteVersion(BaseModel):
    id: str
    note_id: str
    title: str
    content: str
    version: int
    created_at: str

DATA_FILE = "notes_data.json"

def load_data():
    """Load notes data from JSON file"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return {"notes": {}, "versions": {}}

def save_data(data):
    """Save notes data to JSON file"""
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def create_note_version(note_id: str, title: str, content: str, version: int):
    """Create a new version of a note"""
    version_id = str(uuid.uuid4())
    version_data = {
        "id": version_id,
        "note_id": note_id,
        "title": title,
        "content": content,
        "version": version,
        "created_at": datetime.now().isoformat()
    }
    return version_data

# API Routes
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Serve the main notes app interface"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/notes/")
async def create_note(note: NoteCreate):
    """Create a new note"""
    data = load_data()
    note_id = str(uuid.uuid4())
    now = datetime.now().isoformat()
    
    new_note = {
        "id": note_id,
        "title": note.title,
        "content": note.content,
        "created_at": now,
        "updated_at": now,
        "version": 1
    }
    
    version_data = create_note_version(note_id, note.title, note.content, 1)
    
    data["notes"][note_id] = new_note
    data["versions"][version_data["id"]] = version_data
    
    save_data(data)
    return new_note

@app.get("/api/notes/")
async def get_notes():
    """Get all notes"""
    data = load_data()
    return list(data["notes"].values())

@app.get("/api/notes/{note_id}")
async def get_note(note_id: str):
    """Get a specific note"""
    data = load_data()
    if note_id not in data["notes"]:
        raise HTTPException(status_code=404, detail="Note not found")
    return data["notes"][note_id]

@app.put("/api/notes/{note_id}")
async def update_note(note_id: str, note_update: NoteUpdate):
    """Update a note and create a new version"""
    data = load_data()
    if note_id not in data["notes"]:
        raise HTTPException(status_code=404, detail="Note not found")
    
    existing_note = data["notes"][note_id]
    new_version = existing_note["version"] + 1
    
    # Create new version before updating
    version_data = create_note_version(
        note_id,
        note_update.title or existing_note["title"],
        note_update.content or existing_note["content"],
        new_version
    )
    
    # Update the note
    updated_note = existing_note.copy()
    if note_update.title is not None:
        updated_note["title"] = note_update.title
    if note_update.content is not None:
        updated_note["content"] = note_update.content
    updated_note["updated_at"] = datetime.now().isoformat()
    updated_note["version"] = new_version
    
    data["notes"][note_id] = updated_note
    data["versions"][version_data["id"]] = version_data
    
    save_data(data)
    return updated_note

@app.delete("/api/notes/{note_id}")
async def delete_note(note_id: str):
    """Delete a note"""
    data = load_data()
    if note_id not in data["notes"]:
        raise HTTPException(status_code=404, detail="Note not found")
    
    # Also delete all versions
    versions_to_delete = [v_id for v_id, v_data in data["versions"].items() 
                         if v_data["note_id"] == note_id]
    
    for v_id in versions_to_delete:
        del data["versions"][v_id]
    
    del data["notes"][note_id]
    save_data(data)
    return {"message": "Note deleted successfully"}

@app.get("/api/notes/{note_id}/versions")
async def get_note_versions(note_id: str):
    """Get all versions of a specific note"""
    data = load_data()
    if note_id not in data["notes"]:
        raise HTTPException(status_code=404, detail="Note not found")
    
    versions = [v_data for v_data in data["versions"].values() 
               if v_data["note_id"] == note_id]
    return sorted(versions, key=lambda x: x["version"], reverse=True)

@app.post("/api/notes/{note_id}/restore/{version_id}")
async def restore_note_version(note_id: str, version_id: str):
    """Restore a note to a specific version"""
    data = load_data()
    if note_id not in data["notes"]:
        raise HTTPException(status_code=404, detail="Note not found")
    
    if version_id not in data["versions"]:
        raise HTTPException(status_code=404, detail="Version not found")
    
    version_data = data["versions"][version_id]
    if version_data["note_id"] != note_id:
        raise HTTPException(status_code=400, detail="Version does not belong to this note")
    
    # Create new version with restored content
    existing_note = data["notes"][note_id]
    new_version = existing_note["version"] + 1
    
    # Create version record for the restore action
    restore_version = create_note_version(
        note_id,
        version_data["title"],
        version_data["content"],
        new_version
    )
    
    # Update the note with restored content
    restored_note = existing_note.copy()
    restored_note["title"] = version_data["title"]
    restored_note["content"] = version_data["content"]
    restored_note["updated_at"] = datetime.now().isoformat()
    restored_note["version"] = new_version
    
    data["notes"][note_id] = restored_note
    data["versions"][restore_version["id"]] = restore_version
    
    save_data(data)
    return restored_note

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)```
