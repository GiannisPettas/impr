"""
Size Filter Node - Φιλτράρει εικόνες βάσει μεγέθους
"""
from PIL import Image
from src.core.node import BaseNode, Port, PortType


class SizeFilterNode(BaseNode):
    """Φιλτράρει εικόνες βάσει ελάχιστου μεγέθους (width/height)."""
    
    name = "size_check"
    ui_name = "Size Check"
    description = "Filter images by minimum width/height"
    category = "condition"
    
    def __init__(self):
        super().__init__()
        
        self.inputs = [
            Port("images", PortType.IMAGE, is_input=True),
        ]
        self.outputs = [
            Port("passed", PortType.IMAGE, is_input=False),  # Εικόνες που πέρασαν
            Port("failed", PortType.IMAGE, is_input=False),  # Εικόνες που απέτυχαν
        ]
        
        # Settings
        self.min_width = 100
        self.min_height = 100
        
        self._setup_ports()
    
    def process(self, inputs: dict) -> dict:
        images = inputs.get("images", [])
        if not isinstance(images, list):
            images = [images] if images else []
        
        passed = []
        failed = []
        
        for img in images:
            if img is None:
                continue
            
            width, height = img.size
            if width >= self.min_width and height >= self.min_height:
                passed.append(img)
            else:
                failed.append(img)
        
        return {"passed": passed, "failed": failed}
