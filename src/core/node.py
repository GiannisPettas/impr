"""
Node System - Η καρδιά του workflow engine
==========================================

Εδώ ορίζουμε τι είναι ένα Node και πώς συνδέονται μεταξύ τους.

Concepts:
- Port: Σημείο σύνδεσης (input ή output)
- BaseNode: Abstract class για όλα τα nodes
- Connection: Σύνδεση μεταξύ δύο ports
"""

from dataclasses import dataclass, field
from typing import Any, Optional
from enum import Enum
import uuid


class PortType(Enum):
    """Τύποι δεδομένων που μπορεί να μεταφέρει ένα port (πάντα list)"""
    IMAGE = "image"       # list[PIL.Image]
    TEXT = "text"         # list[str]
    NUMBER = "number"     # list[int | float]
    PATH = "path"         # list[Path]
    ANY = "any"           # list[Any]


@dataclass
class Port:
    """
    Ένα σημείο σύνδεσης πάνω σε έναν κόμβο.
    
    Παράδειγμα: Ένα ResizeNode μπορεί να έχει:
    - Input port: "images" (τύπου IMAGE → list[PIL.Image])
    - Output port: "resized" (τύπου IMAGE → list[PIL.Image])
    
    Attributes:
        name: Όνομα του port (εμφανίζεται στο UI)
        port_type: Τι τύπο δεδομένων δέχεται/στέλνει (πάντα list)
        is_input: True = δέχεται δεδομένα, False = στέλνει
    """
    name: str
    port_type: PortType
    is_input: bool
    
    # Το node που ανήκει αυτό το port (θα συμπληρωθεί αργότερα)
    node: Optional["BaseNode"] = field(default=None, repr=False)


@dataclass
class Connection:
    """
    Μια σύνδεση μεταξύ δύο ports.
    
    Πάντα: output port → input port
    
    Παράδειγμα:
        ImageDropNode.output → ResizeNode.input
    """
    from_node_id: str
    from_port: str
    to_node_id: str
    to_port: str


class BaseNode:
    """
    Abstract base class για όλα τα nodes.
    
    Κάθε node πρέπει να κάνει override:
    - inputs: list των input ports
    - outputs: list των output ports
    - process(): η λογική του node
    
    Attributes:
        node_id: Μοναδικό ID (auto-generated)
        name: Unique identifier (lowercase, no spaces, a-z 0-9 _ only)
        ui_name: Display name στο UI
        description: Περιγραφή για help/tooltips
        category: Κατηγορία (Input, Filter, Output, κλπ)
        x, y: Position στο canvas
    """
    
    # Override αυτά στα subclasses
    name: str = "base_node"           # Unique ID: lowercase, no spaces
    ui_name: str = "Base Node"        # Display name για UI
    description: str = ""              # Help text
    category: str = "general"          # lowercase: input, filter, output, etc.
    
    def __init__(self):
        # Μοναδικό ID για κάθε instance
        self.node_id: str = str(uuid.uuid4())[:8]
        
        # Position στο canvas (pixels)
        self.x: float = 0
        self.y: float = 0
        
        # Ports - θα οριστούν από τα subclasses
        self.inputs: list[Port] = []
        self.outputs: list[Port] = []
        
        # Αποθηκεύουμε τα αποτελέσματα του process()
        self._output_data: dict[str, Any] = {}
        
        # Setup τα ports
        self._setup_ports()
    
    def _setup_ports(self):
        """Συνδέει τα ports με αυτό το node"""
        for port in self.inputs + self.outputs:
            port.node = self
    
    def process(self, inputs: dict[str, Any]) -> dict[str, Any]:
        """
        Η κύρια λογική του node.
        
        Args:
            inputs: Dict με τα δεδομένα από τα input ports
                    π.χ. {"image": <PIL.Image>}
        
        Returns:
            Dict με τα δεδομένα για τα output ports
            π.χ. {"resized": <PIL.Image>}
        
        Override αυτό σε κάθε subclass!
        """
        raise NotImplementedError("Subclasses must implement process()")
    
    def get_input_port(self, name: str) -> Optional[Port]:
        """Βρίσκει ένα input port με βάση το όνομα"""
        for port in self.inputs:
            if port.name == name:
                return port
        return None
    
    def get_output_port(self, name: str) -> Optional[Port]:
        """Βρίσκει ένα output port με βάση το όνομα"""
        for port in self.outputs:
            if port.name == name:
                return port
        return None
    
    def to_dict(self) -> dict:
        """Serialize για αποθήκευση σε JSON"""
        return {
            "node_id": self.node_id,
            "type": self.__class__.__name__,
            "x": self.x,
            "y": self.y,
        }
    
    def __repr__(self):
        return f"<{self.__class__.__name__} id={self.node_id}>"
