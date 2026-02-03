# Architecture

Technical documentation for developers and contributors.

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        UI Layer                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │ MainWindow  │  │ NodeCanvas  │  │ Panels (Properties, │  │
│  │             │  │ (drag/drop) │  │ Logs, Thumbnails)   │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└────────────────────────────┬────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────┐
│                       Core Engine                           │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │ Workflow    │  │ Executor    │  │ Plugin Loader       │  │
│  │ Manager     │  │ (runs nodes)│  │ (loads .py files)   │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└────────────────────────────┬────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────┐
│                       Data Layer                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │ Image Cache │  │ Undo Stack  │  │ Workflow Files      │  │
│  │ (Pillow)    │  │ (history)   │  │ (JSON)              │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## Directory Structure

```
src/
├── core/           # Engine logic (no UI code)
│   ├── node.py     # BaseNode, NodePort classes
│   ├── workflow.py # Workflow save/load/manage
│   ├── executor.py # Runs the node graph
│   └── plugin.py   # Dynamic plugin loading
│
├── nodes/          # Built-in node implementations
│   ├── input.py    # ImageDropNode, FolderScanNode
│   ├── filters.py  # ResizeNode, CropNode, etc.
│   ├── conditions.py # FileSizeCondition, etc.
│   └── output.py   # SaveToFolderNode, CopyNode
│
├── ui/             # PySide6 UI components
│   ├── main_window.py
│   ├── node_canvas.py   # The blueprint-style editor
│   ├── node_widget.py   # Visual representation of nodes
│   └── panels.py        # Side panels
│
└── utils/          # Helper functions
    ├── image.py    # Thumbnail generation, format conversion
    └── logging.py  # Process logging system
```

---

## Core Concepts

### Node

A processing unit with inputs and outputs.

```python
class BaseNode:
    node_id: str          # Unique identifier
    inputs: list[Port]    # Input ports
    outputs: list[Port]   # Output ports
    
    def process(self, context) -> dict:
        """Execute this node's logic"""
        pass
```

### Port

Connection point on a node.

```python
class Port:
    name: str           # "image", "output", etc.
    port_type: str      # "image", "text", "number", "any"
    is_input: bool      # True = receives data
```

### Workflow

Collection of nodes and their connections.

```python
class Workflow:
    nodes: dict[str, BaseNode]
    connections: list[Connection]
    
    def save(self, path: str)    # Save to JSON
    def load(self, path: str)    # Load from JSON
    def execute(self)            # Run the graph
```

---

## Data Flow

```
1. User drops images onto ImageDropNode
                    │
                    ▼
2. Executor finds nodes with no unfulfilled inputs
                    │
                    ▼
3. Each node.process() is called in order
                    │
                    ▼
4. Output data flows through connections
                    │
                    ▼
5. Final nodes (SaveToFolder) write to disk
```

---

## Plugin System

Plugins live in the `plugins/` directory and are loaded at startup.

### Creating a Filter Plugin

```python
# plugins/my_filter.py
from src.core.plugin import FilterPlugin

class MyFilter(FilterPlugin):
    name = "My Filter"
    category = "Color"
    
    # Define parameters that appear in UI
    parameters = [
        {"name": "intensity", "type": "float", "default": 1.0, "min": 0, "max": 2}
    ]
    
    def process(self, image, intensity=1.0):
        # image is a Pillow Image object
        # Return modified image
        return image
```

### Creating a Custom Node

```python
# plugins/my_node.py
from src.core.node import BaseNode, Port

class MySplitterNode(BaseNode):
    name = "Image Splitter"
    category = "Utility"
    
    inputs = [Port("image", "image", is_input=True)]
    outputs = [
        Port("red", "image", is_input=False),
        Port("green", "image", is_input=False),
        Port("blue", "image", is_input=False),
    ]
    
    def process(self, context):
        img = context.get_input("image")
        r, g, b = img.split()
        return {"red": r, "green": g, "blue": b}
```

---

## Non-Destructive Guarantee

**Original files are NEVER modified.**

1. Images are loaded as read-only into memory
2. All processing creates new Image objects
3. Outputs are written to new files only
4. If output path exists, add suffix: `photo.jpg` → `photo_1.jpg`

---

## Undo System

Every operation is tracked and reversible.

```python
class Operation:
    timestamp: datetime
    files_created: list[Path]   # For undo: delete these
    description: str            # "Saved 5 images to output/"

class UndoStack:
    def push(op: Operation)     # After each action
    def undo()                  # Ctrl+Z
    def redo()                  # Ctrl+Y
```

---

## Tech Stack

| Component | Technology |
|-----------|------------|
| UI Framework | PySide6 (Qt 6) |
| Image Processing | Pillow |
| Workflow Storage | JSON |
| Plugin System | Python importlib |
