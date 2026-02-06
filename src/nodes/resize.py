"""
Resize Node - Αλλάζει το μέγεθος εικόνας
"""
from PIL import Image
from src.core.node import BaseNode, Port, PortType


class ResizeNode(BaseNode):
    """Αλλάζει το μέγεθος εικόνας σε συγκεκριμένες διαστάσεις."""
    
    name = "resize"
    ui_name = "Resize"
    description = "Resize images to specified dimensions"
    category = "filter"
    
    def __init__(self):
        super().__init__()
        
        self.inputs = [
            Port("images", PortType.IMAGE, is_input=True),
        ]
        self.outputs = [
            Port("resized", PortType.IMAGE, is_input=False),
        ]
        
        # Settings
        self.width = 800
        self.height = 600
        self.keep_aspect = True
        
        self._setup_ports()
    
    def process(self, inputs: dict) -> dict:
        images = inputs.get("images", [])
        if not isinstance(images, list):
            images = [images] if images else []
        
        results = []
        for img in images:
            if img is None:
                continue
            
            if self.keep_aspect:
                img_copy = img.copy()
                img_copy.thumbnail((self.width, self.height))
                results.append(img_copy)
            else:
                results.append(img.resize((self.width, self.height)))
        
        return {"resized": results}
