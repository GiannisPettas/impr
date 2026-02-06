"""
Preview Node - Εμφανίζει preview εικόνων
"""
from PIL import Image
from src.core.node import BaseNode, Port, PortType


class PreviewNode(BaseNode):
    """Εμφανίζει preview των εικόνων (για debugging)."""
    
    name = "preview"
    ui_name = "Preview"
    description = "Display image preview (for debugging)"
    category = "general"
    
    def __init__(self):
        super().__init__()
        
        self.inputs = [
            Port("images", PortType.IMAGE, is_input=True),
        ]
        self.outputs = [
            Port("images", PortType.IMAGE, is_input=False),  # Pass-through
        ]
        
        # Thumbnail settings
        self.thumbnail_size = (200, 200)
        self._thumbnails = []  # Για το UI να διαβάσει
        
        self._setup_ports()
    
    def process(self, inputs: dict) -> dict:
        images = inputs.get("images", [])
        if not isinstance(images, list):
            images = [images] if images else []
        
        self._thumbnails = []
        for img in images:
            if img is None:
                continue
            
            # Δημιούργησε thumbnail για preview
            thumb = img.copy()
            thumb.thumbnail(self.thumbnail_size)
            self._thumbnails.append(thumb)
        
        # Pass-through τα original images
        return {"images": images}
    
    @property
    def thumbnails(self):
        """Επιστρέφει τα thumbnails για το UI"""
        return self._thumbnails
