# Impr 🎨

**Node-based Image Processing Workflow Tool**

Drag & drop images, create visual workflows with nodes (like Unreal Blueprints), and batch process photos with filters, conditions, and mass rename.

![Status](https://img.shields.io/badge/status-in%20development-yellow)
![Python](https://img.shields.io/badge/python-3.10+-blue)
![License](https://img.shields.io/badge/license-MIT-green)

---

## ✨ Features

- 🖱️ **Drag & Drop** - Drop images directly onto the canvas
- 🔗 **Node-based Workflow** - Connect nodes with visual connections
- 🔌 **Plugin System** - Create custom filters (even AI models)
- 📁 **Batch Processing** - Process multiple images at once
- 🔄 **Non-destructive** - Original files are never modified
- ↩️ **Undo/Redo** - Full history for every operation
- 💾 **Save Workflows** - Save and reuse your workflows

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+

### Installation

```bash
# Clone the repo
git clone https://github.com/yourusername/impr.git
cd impr

# Install dependencies
pip install -r requirements.txt

# Run
python main.py
```

---

## 📁 Project Structure

```
Impr/
├── main.py              # Entry point
├── requirements.txt     # Dependencies
├── src/
│   ├── core/           # Node system, workflow engine
│   ├── nodes/          # Built-in node types
│   ├── ui/             # UI components
│   └── utils/          # Helpers
├── plugins/            # Custom filters
└── workflows/          # Saved workflows
```

---

## 🔌 Creating Plugins

```python
# plugins/my_filter.py
from src.core.plugin import FilterPlugin

class MyFilter(FilterPlugin):
    name = "My Cool Filter"
    
    def process(self, image):
        # Your magic here
        return modified_image
```

---

## 🛠️ Tech Stack

- **UI**: PySide6 (Qt for Python)
- **Image Processing**: Pillow
- **Plugin System**: Dynamic Python imports

---

## 📜 License

MIT License

---

## 🤝 Contributing

Contributions welcome! Open an issue or pull request.
