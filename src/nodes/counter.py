"""
Counter Node - Μετράει πόσες εικόνες περνάνε
"""
from PIL import Image
from src.core.node import BaseNode, Port, PortType


class CounterNode(BaseNode):
    """Μετράει τον αριθμό των εικόνων που περνάνε."""
    
    name = "counter"
    ui_name = "Counter"
    description = "Count how many images pass through"
    category = "general"
    
    def __init__(self):
        super().__init__()
        
        self.inputs = [
            Port("images", PortType.IMAGE, is_input=True),
        ]
        self.outputs = [
            Port("images", PortType.IMAGE, is_input=False),  # Pass-through
            Port("count", PortType.NUMBER, is_input=False),   # Αριθμός εικόνων
        ]
        
        self._count = 0
        
        self._setup_ports()
    
    def process(self, inputs: dict) -> dict:
        images = inputs.get("images", [])
        if not isinstance(images, list):
            images = [images] if images else []
        
        # Μέτρησε μόνο τις valid εικόνες
        valid_images = [img for img in images if img is not None]
        self._count = len(valid_images)
        
        print(f"Counter: {self._count} images")
        
        return {
            "images": valid_images,
            "count": self._count
        }
    
    @property
    def count(self):
        """Ο τελευταίος count"""
        return self._count
