"""
Save To Folder Node - Αποθηκεύει εικόνες σε φάκελο
"""
from pathlib import Path
from PIL import Image
from src.core.node import BaseNode, Port, PortType


class SaveToFolderNode(BaseNode):
    """Αποθηκεύει εικόνες σε συγκεκριμένο φάκελο."""
    
    name = "save_to_folder"
    ui_name = "Save to Folder"
    description = "Save images to a specified folder"
    category = "output"
    
    def __init__(self):
        super().__init__()
        
        self.inputs = [
            Port("images", PortType.IMAGE, is_input=True),
        ]
        self.outputs = [
            Port("paths", PortType.PATH, is_input=False),  # Τα paths που αποθηκεύτηκαν
        ]
        
        # Settings
        self.output_folder = Path("./output")
        self.format = "JPEG"  # JPEG, PNG, WEBP
        self.quality = 85  # για JPEG
        
        self._setup_ports()
    
    def process(self, inputs: dict) -> dict:
        images = inputs.get("images", [])
        if not isinstance(images, list):
            images = [images] if images else []
        
        # Δημιούργησε τον φάκελο αν δεν υπάρχει
        self.output_folder.mkdir(parents=True, exist_ok=True)
        
        saved_paths = []
        for i, img in enumerate(images):
            if img is None:
                continue
            
            # Χρησιμοποίησε το original filename αν υπάρχει
            source_path = img.info.get('source_path', '')
            if source_path:
                name = Path(source_path).stem
            else:
                name = f"image_{i:04d}"
            
            # Extension ανάλογα με format
            ext = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp"}.get(self.format, ".jpg")
            output_path = self.output_folder / f"{name}{ext}"
            
            # Αποθήκευση
            save_kwargs = {}
            if self.format == "JPEG":
                save_kwargs = {"quality": self.quality}
                if img.mode == "RGBA":
                    img = img.convert("RGB")
            
            img.save(output_path, self.format, **save_kwargs)
            saved_paths.append(output_path)
        
        return {"paths": saved_paths}
