"""
Blur Node - Εφαρμόζει θόλωμα στην εικόνα
"""
from PIL import Image, ImageFilter
from src.core.node import BaseNode, Port, PortType


class BlurNode(BaseNode):
    """Εφαρμόζει Gaussian blur στις εικόνες."""
    
    name = "blur"
    ui_name = "Blur"
    description = "Apply Gaussian blur to images"
    category = "filter"
    
    def __init__(self):
        super().__init__()
        
        self.inputs = [
            Port("images", PortType.IMAGE, is_input=True),
        ]
        self.outputs = [
            Port("blurred", PortType.IMAGE, is_input=False),
        ]
        
        # Settings
        self.radius = 5  # Blur radius
        
        self._setup_ports()
    
    def process(self, inputs: dict) -> dict:
        images = inputs.get("images", [])
        if not isinstance(images, list):
            images = [images] if images else []
        
        results = []
        for img in images:
            if img is None:
                continue
            blurred = img.filter(ImageFilter.GaussianBlur(radius=self.radius))
            results.append(blurred)
        
        return {"blurred": results}
