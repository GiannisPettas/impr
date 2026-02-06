"""
Rename Node - Μετονομάζει αρχεία με pattern
"""
from pathlib import Path
from datetime import datetime
from PIL import Image
from src.core.node import BaseNode, Port, PortType


class RenameNode(BaseNode):
    """Μετονομάζει τα αρχεία εικόνων βάσει pattern."""
    
    name = "rename"
    ui_name = "Rename"
    description = "Rename image files using a pattern"
    category = "filter"
    
    def __init__(self):
        super().__init__()
        
        self.inputs = [
            Port("images", PortType.IMAGE, is_input=True),
        ]
        self.outputs = [
            Port("renamed", PortType.IMAGE, is_input=False),
        ]
        
        # Settings
        # Available placeholders: {n}, {date}, {time}, {original}
        self.pattern = "{original}_{n}"
        self.start_number = 1
        
        self._setup_ports()
    
    def process(self, inputs: dict) -> dict:
        images = inputs.get("images", [])
        if not isinstance(images, list):
            images = [images] if images else []
        
        now = datetime.now()
        date_str = now.strftime("%Y%m%d")
        time_str = now.strftime("%H%M%S")
        
        results = []
        for i, img in enumerate(images):
            if img is None:
                continue
            
            # Πάρε το original name
            source_path = img.info.get('source_path', '')
            original = Path(source_path).stem if source_path else f"image"
            
            # Δημιούργησε το νέο όνομα
            new_name = self.pattern.format(
                n=self.start_number + i,
                date=date_str,
                time=time_str,
                original=original,
            )
            
            # Αποθήκευσε το νέο όνομα στο image info
            img.info['new_name'] = new_name
            results.append(img)
        
        return {"renamed": results}
