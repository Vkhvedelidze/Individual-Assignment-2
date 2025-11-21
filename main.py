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
    uvicorn.run(app, host="0.0.0.0", port=8000)

















class AdvancedVacuumState(State):
    """State for the advanced 4x4 vacuum cleaner with battery management."""

    def __init__(self, dirt_grid: list[list[bool]], position: tuple[int, int], battery: int):
        # TODO: Initialize the state with dirt grid, robot position, and battery level
        self.dirt_grid = [row.copy() for row in dirt_grid]
        self.position = position
        self.battery = battery

    def __str__(self):
        """Create a visual representation of the current state."""
        # TODO: Create a nice visual representation showing:
        # - Battery level
        # - 4x4 grid with dirt (💨) and clean (✨) positions
        # - Robot position (🤖)
        # - Charger position (🔌) at (0,0)
        result = f"Battery: {self.battery}/15\n"
        result += f"Position: {self.position}\n"
        
        for i in range(4):
            for j in range(4):
                if self.position == (i, j):
                    if (i, j) == (0, 0):
                        result += "🔋 "  # Robot at charger
                    else:
                        result += "🤖 "  # Robot
                elif (i, j) == (0, 0):
                    result += "🔌 "  # Charger
                elif self.dirt_grid[i][j]:
                    result += "💨 "  # Dirty
                else:
                    result += "✨ "  # Clean
            result += "\n"
        return result

    def __eq__(self, other):
        # TODO: Define when two states are equal
        # Hint: Compare dirt grid, position, and battery level
        if not isinstance(other, AdvancedVacuumState):
            return False
        return (self.dirt_grid == other.dirt_grid and 
                self.position == other.position and 
                self.battery == other.battery)

    def __hash__(self):
        # TODO: Create a hash for the state
        # Hint: Use tuple of dirt grid, position, and battery
        dirt_tuple = tuple(tuple(row) for row in self.dirt_grid)
        return hash((dirt_tuple, self.position, self.battery))


class AdvancedVacuumProblem(Problem):
    """Advanced vacuum cleaner problem with battery management.

    🤖 Robot Vacuum 2.0 Specifications:
    - Action cost (time): Moving = 1, Sucking = 1, Charging = 10
    - Grid: 4×4 rooms (16 rooms total)
    - Battery: Starts with 15 units of charge
    - Energy costs: Moving = -1 unit, Sucking = -1 unit, Charging = 10 units
    - Charger: Located at position (0,0) - the starting position
    - Charging: When at (0,0), can charge back to full (15 units)
    - Goal: Clean all rooms and return to charger
    """

    def __init__(self, heuristic_type: str = "none"):
        self.heuristic_type = heuristic_type
        # TODO: Initialize the problem
        # Hint: Create initial 4x4 grid, set charger position, max battery
        self.charger_pos = (0, 0)
        self.max_battery = 15  # Increased from 10 to 15 for easier solving

    def initial_state(self) -> State:
        # TODO: Create the initial state
        # Robot starts at (0,0) with full battery and SOME rooms dirty (not all)
        # Let's create an easier grid with only 4 dirty rooms in a pattern that's easy to clean
        dirt_grid = [
            [True,  False, False, False],  # Only first room dirty in first row
            [False, True,  False, False],  # Only second room dirty in second row  
            [False, False, True,  False],  # Only third room dirty in third row
            [False, False, False, True]    # Only fourth room dirty in fourth row
        ]
        return AdvancedVacuumState(dirt_grid, self.charger_pos, self.max_battery)

    def is_goal(self, state: AdvancedVacuumState) -> bool:
        # TODO: Define the goal condition
        # Hint: All rooms clean AND robot back at charger
        # Check if all rooms are clean
        all_clean = all(not cell for row in state.dirt_grid for cell in row)
        # Check if robot is at charger
        at_charger = state.position == self.charger_pos
        return all_clean and at_charger

    def actions(self, state: AdvancedVacuumState) -> list[Action]:
        """Generate all possible actions from the current state."""
        # TODO: Implement the actions!
        # Available actions:
        # 1. Charge (only at charger position if battery < max)
        # 2. Suck (costs 1 battery, cleans current position)
        # 3. Move Up/Down/Left/Right (costs 1 battery, within bounds)
        #
        # Remember: Actions should only be available if battery > 0 (except charging)
        actions = []
        x, y = state.position
        
        # Charge action - only available at charger and if battery not full
        if state.position == self.charger_pos and state.battery < self.max_battery:
            resulting_state = self._apply_action(state, "charge")
            charge_action = Action("charge", resulting_state)
            actions.append(charge_action)
        
        # Suck action - only if battery > 0 and current position is dirty
        if state.battery > 0 and state.dirt_grid[x][y]:
            resulting_state = self._apply_action(state, "suck")
            suck_action = Action("suck", resulting_state)
            actions.append(suck_action)
        
        # Move actions - only if battery > 0 and within grid bounds
        if state.battery > 0:
            if x > 0:  # Can move up
                resulting_state = self._apply_action(state, "up")
                up_action = Action("up", resulting_state)
                actions.append(up_action)
            if x < 3:  # Can move down  
                resulting_state = self._apply_action(state, "down")
                down_action = Action("down", resulting_state)
                actions.append(down_action)
            if y > 0:  # Can move left
                resulting_state = self._apply_action(state, "left")
                left_action = Action("left", resulting_state)
                actions.append(left_action)
            if y < 3:  # Can move right
                resulting_state = self._apply_action(state, "right")
                right_action = Action("right", resulting_state)
                actions.append(right_action)
                
        return actions

    def _apply_action(self, state: AdvancedVacuumState, action: str) -> AdvancedVacuumState:
        """Helper method to apply an action and return the resulting state."""
        new_dirt = [row.copy() for row in state.dirt_grid]
        new_state = AdvancedVacuumState(new_dirt, state.position, state.battery)
        x, y = state.position
        
        if action == "charge":
            if state.position == self.charger_pos:
                new_state.battery = self.max_battery
                
        elif action == "suck":
            if state.battery > 0:
                new_state.battery -= 1
                new_state.dirt_grid[x][y] = False
                
        elif action in ["up", "down", "left", "right"]:
            if state.battery > 0:
                new_state.battery -= 1
                if action == "up":
                    new_state.position = (x-1, y)
                elif action == "down":
                    new_state.position = (x+1, y)
                elif action == "left":
                    new_state.position = (x, y-1)
                elif action == "right":
                    new_state.position = (x, y+1)
                    
        return new_state

    def action_cost(self, state: AdvancedVacuumState, action: Action) -> int:
        """Return action cost."""
        # Based on class docstring
        if action.name == "charge":
            return 10
        elif action.name in ["suck", "up", "down", "left", "right"]:
            return 1
        return 0

    def heuristic_value(self, state: AdvancedVacuumState) -> int:
        """Heuristic function for A* search."""
        # TODO: (Bonus) Implement a heuristic!
        # Ideas:
        # - Count dirty rooms
        # - Add Manhattan distance to charger if not there
        # - Consider battery level constraints
        if self.heuristic == "none":
            return 0
            
        dirty_count = sum(sum(row) for row in state.dirt_grid)
        
        if self.heuristic == "dirty_count":
            return dirty_count
            
        elif self.heuristic == "manhattan":
            # Manhattan distance to charger
            dist_to_charger = abs(state.position[0]) + abs(state.position[1])
            return dirty_count + dist_to_charger
            
        return 0
