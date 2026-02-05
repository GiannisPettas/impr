"""
Image Drop Node
===============

Node που δέχεται drag-drop εικόνες.
"""

from pathlib import Path
from PIL import Image
from src.core.node import BaseNode, Port, PortType


class ImageDropNode(BaseNode):
    """
    Node που δέχεται drag-drop εικόνες.
    
    Ο χρήστης σύρει εικόνες πάνω του, και αυτές βγαίνουν
    από το output port για να πάνε στα επόμενα nodes.
    
    Inputs: Κανένα (δέχεται drag-drop)
    Outputs: 
        - images: Λίστα με τις εικόνες
        - paths: Λίστα με τα paths των αρχείων
    """
    
    # === Node Identity ===
    name = "image_drop"  # Unique ID: lowercase, no spaces
    ui_name = "Image Drop"  # Display name
    description = "Drag and drop images to add them to the workflow"
    category = "input"  # lowercase!
    
    def __init__(self):
        super().__init__()
        
        # Αυτό το node δεν έχει input ports (δέχεται drag-drop)
        self.inputs = []
        
        # Output ports
        self.outputs = [
            Port("images", PortType.IMAGE, is_input=False),
            Port("paths", PortType.PATH, is_input=False),
        ]
        
        # Εσωτερικό storage για τις εικόνες
        self._image_paths: list[Path] = []
        
        self._setup_ports()
    
    def add_images(self, paths: list[str | Path]):
        """Προσθέτει εικόνες στο node (καλείται από το UI μετά το drop)"""
        for path in paths:
            p = Path(path)
            if p.exists() and p.suffix.lower() in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']:
                self._image_paths.append(p)
    
    def clear_images(self):
        """Καθαρίζει όλες τις εικόνες"""
        self._image_paths.clear()
    
    def process(self, inputs: dict) -> dict:
        """Φορτώνει τις εικόνες και τις στέλνει στο output"""
        images = []
        for path in self._image_paths:
            try:
                img = Image.open(path)
                img.info['source_path'] = str(path)
                images.append(img)
            except Exception as e:
                print(f"Error loading {path}: {e}")
        
        return {
            "images": images,
            "paths": self._image_paths.copy()
        }
    
    @property
    def image_count(self) -> int:
        """Πόσες εικόνες έχει το node"""
        return len(self._image_paths)
