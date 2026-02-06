"""
Format Filter Node - Φιλτράρει εικόνες βάσει format
"""
from pathlib import Path
from PIL import Image
from src.core.node import BaseNode, Port, PortType


class FormatFilterNode(BaseNode):
    """Φιλτράρει εικόνες βάσει του format τους (JPEG, PNG, κλπ)."""
    
    name = "format_check"
    ui_name = "Format Check"
    description = "Filter images by file format (JPEG, PNG, etc.)"
    category = "condition"
    
    def __init__(self):
        super().__init__()
        
        self.inputs = [
            Port("images", PortType.IMAGE, is_input=True),
        ]
        self.outputs = [
            Port("matched", PortType.IMAGE, is_input=False),
            Port("other", PortType.IMAGE, is_input=False),
        ]
        
        # Settings - ποια formats να κρατήσει
        self.allowed_formats = {"JPEG", "JPG"}  # Default: μόνο JPEG
        
        self._setup_ports()
    
    def process(self, inputs: dict) -> dict:
        images = inputs.get("images", [])
        if not isinstance(images, list):
            images = [images] if images else []
        
        matched = []
        other = []
        
        for img in images:
            if img is None:
                continue
            
            # Πάρε το format
            fmt = img.format or "UNKNOWN"
            
            if fmt.upper() in {f.upper() for f in self.allowed_formats}:
                matched.append(img)
            else:
                other.append(img)
        
        return {"matched": matched, "other": other}
