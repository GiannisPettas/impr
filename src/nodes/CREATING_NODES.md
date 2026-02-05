# Creating Custom Nodes 🔧

Οδηγός για να φτιάξεις τα δικά σου nodes.

---

## Quick Start

Κάθε node = 1 αρχείο Python. Βάλ' το στο `src/nodes/` ή `plugins/`.

```python
from src.core.node import BaseNode, Port, PortType

class MyCustomNode(BaseNode):
    # === REQUIRED ===
    name = "my_custom_node"     # Unique ID: lowercase, a-z 0-9 _ only
    ui_name = "My Custom Node"  # Display name στο UI
    category = "filter"          # Built-in: input, filter, condition, output
                                  # Custom: ai, export, transform, ότι θες!
    
    # === OPTIONAL ===
    description = "Does something cool"
    
    def __init__(self):
        super().__init__()
        
        # Define ports
        self.inputs = [
            Port("image", PortType.IMAGE, is_input=True),
        ]
        self.outputs = [
            Port("result", PortType.IMAGE, is_input=False),
        ]
        self._setup_ports()
    
    def process(self, inputs: dict) -> dict:
        """Η λογική του node"""
        image = inputs.get("image")
        
        # ... κάνε κάτι με την εικόνα ...
        
        return {"result": processed_image}
```

---

## Node Identity

| Attribute | Required | Rules |
|-----------|----------|-------|
| `name` | ✅ | Unique, lowercase, `a-z`, `0-9`, `_` only |
| `ui_name` | ✅ | Free text - εμφανίζεται στο menu |
| `description` | ❌ | Help text για tooltips |
| `category` | ✅ | lowercase: `input`, `filter`, `condition`, `output`, or custom |

**Παράδειγμα:**
```python
name = "blur_gaussian"
ui_name = "Gaussian Blur"
description = "Apply a Gaussian blur filter to the image"
category = "filter"
```

---

## Port Types

```python
from src.core.node import PortType

PortType.IMAGE   # PIL.Image object
PortType.TEXT    # String
PortType.NUMBER  # int ή float
PortType.PATH    # File/folder path
PortType.ANY     # Οτιδήποτε
```

**Χρώματα στο UI:**
- 🟥 IMAGE = ροζ
- 🟩 TEXT = πράσινο
- 🟦 NUMBER = μπλε
- 🟨 PATH = κίτρινο
- ⬜ ANY = άσπρο

---

## Input Port

Δέχεται δεδομένα από άλλο node:

```python
self.inputs = [
    Port("image", PortType.IMAGE, is_input=True),
    Port("amount", PortType.NUMBER, is_input=True),
]
```

Στο `process()`:
```python
def process(self, inputs: dict) -> dict:
    image = inputs.get("image")     # PIL.Image ή None
    amount = inputs.get("amount", 10)  # Default value
```

---

## Output Port

Στέλνει δεδομένα στο επόμενο node:

```python
self.outputs = [
    Port("result", PortType.IMAGE, is_input=False),
    Port("info", PortType.TEXT, is_input=False),
]
```

Στο `process()`:
```python
def process(self, inputs: dict) -> dict:
    # ... επεξεργασία ...
    return {
        "result": processed_image,
        "info": "Processed successfully"
    }
```

---

## Complete Example: Resize Node

```python
"""
Resize Node - Αλλάζει το μέγεθος εικόνας
"""
from PIL import Image
from src.core.node import BaseNode, Port, PortType


class ResizeNode(BaseNode):
    name = "resize"
    ui_name = "Resize"
    description = "Resize image to specified dimensions"
    category = "filter"
    
    def __init__(self):
        super().__init__()
        
        self.inputs = [
            Port("image", PortType.IMAGE, is_input=True),
        ]
        self.outputs = [
            Port("resized", PortType.IMAGE, is_input=False),
        ]
        
        # Node settings (μπορεί να αλλάξει από UI)
        self.width = 800
        self.height = 600
        self.keep_aspect = True
        
        self._setup_ports()
    
    def process(self, inputs: dict) -> dict:
        image = inputs.get("image")
        if image is None:
            return {"resized": None}
        
        if self.keep_aspect:
            image.thumbnail((self.width, self.height))
            result = image
        else:
            result = image.resize((self.width, self.height))
        
        return {"resized": result}
```

---

## Tips

1. **Πάντα καλεί `_setup_ports()`** στο τέλος του `__init__()`
2. **Χρησιμοποίησε `.get()` με defaults** για optional inputs
3. **Handle `None` inputs gracefully** - μπορεί να μην υπάρχει connection
4. **Keep source_path** αν αποθηκεύεις path στο `img.info['source_path']`

---

## Auto-Discovery

Το node θα βρεθεί αυτόματα αν:
- ✅ Είναι σε `src/nodes/*.py` ή `plugins/*.py`
- ✅ Κάνει extend το `BaseNode`
- ✅ Έχει valid `name` και `category` (lowercase, a-z 0-9 _ only)

Δεν χρειάζεται να το εγγράψεις χειροκίνητα!
