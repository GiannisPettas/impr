"""
Folder Scan Node
================

Node που σκανάρει έναν φάκελο για εικόνες.
"""

from pathlib import Path
from PIL import Image
from src.core.node import BaseNode, Port, PortType


class FolderScanNode(BaseNode):
    """
    Node που σκανάρει έναν φάκελο για εικόνες.
    
    Ο χρήστης επιλέγει folder, και το node βρίσκει όλες
    τις εικόνες μέσα (recursive ή όχι).
    
    Inputs: Κανένα
    Outputs:
        - images: Οι εικόνες που βρέθηκαν
        - paths: Τα paths τους
    """
    
    # === Node Identity ===
    name = "folder_scan"  # Unique ID: lowercase, no spaces
    ui_name = "Folder Scan"  # Display name
    description = "Scan a folder and find all images inside"
    category = "input"  # lowercase!
    
    # Supported image extensions
    EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff'}
    
    def __init__(self):
        super().__init__()
        
        self.inputs = []
        self.outputs = [
            Port("images", PortType.IMAGE, is_input=False),
            Port("paths", PortType.PATH, is_input=False),
        ]
        
        # Settings
        self.folder_path: Path | None = None
        self.recursive: bool = True  # Scan subfolders too
        
        self._setup_ports()
    
    def set_folder(self, path: str | Path):
        """Ορίζει τον φάκελο για scan"""
        self.folder_path = Path(path)
    
    def process(self, inputs: dict) -> dict:
        """Σκανάρει τον φάκελο και φορτώνει τις εικόνες"""
        if not self.folder_path or not self.folder_path.exists():
            return {"images": [], "paths": []}
        
        # Βρες όλα τα αρχεία
        if self.recursive:
            files = self.folder_path.rglob("*")
        else:
            files = self.folder_path.glob("*")
        
        # Φιλτράρισμα μόνο εικόνες
        image_paths = [f for f in files if f.suffix.lower() in self.EXTENSIONS]
        
        # Φόρτωση
        images = []
        valid_paths = []
        for path in image_paths:
            try:
                img = Image.open(path)
                img.info['source_path'] = str(path)
                images.append(img)
                valid_paths.append(path)
            except Exception as e:
                print(f"Error loading {path}: {e}")
        
        return {
            "images": images,
            "paths": valid_paths
        }
