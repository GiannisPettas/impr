"""
Input Nodes - Nodes που φέρνουν δεδομένα στο workflow
=====================================================

Αυτά είναι τα "entry points" του workflow - από εδώ μπαίνουν οι εικόνες.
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
    
    name = "Image Drop"
    category = "Input"
    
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
        """
        Προσθέτει εικόνες στο node (καλείται από το UI μετά το drop).
        
        Args:
            paths: Λίστα με paths προς εικόνες
        """
        for path in paths:
            p = Path(path)
            if p.exists() and p.suffix.lower() in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']:
                self._image_paths.append(p)
    
    def clear_images(self):
        """Καθαρίζει όλες τις εικόνες"""
        self._image_paths.clear()
    
    def process(self, inputs: dict) -> dict:
        """
        Φορτώνει τις εικόνες και τις στέλνει στο output.
        
        Returns:
            {
                "images": [<PIL.Image>, <PIL.Image>, ...],
                "paths": [Path(...), Path(...), ...]
            }
        """
        images = []
        for path in self._image_paths:
            try:
                img = Image.open(path)
                # Κρατάμε το original path στο image object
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
    
    name = "Folder Scan"
    category = "Input"
    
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
        """
        Σκανάρει τον φάκελο και φορτώνει τις εικόνες.
        """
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
