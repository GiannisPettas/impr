"""
Connection Manager - Διαχείριση συνδέσεων μεταξύ nodes
Κανένα Qt dependency εδώ!
"""

from src.core.node import Connection, Port, PortType


class ConnectionManager:
    """Διαχειρίζεται τα connections μεταξύ node ports."""
    
    def __init__(self):
        self.connections: list[Connection] = []
    
    def add(self, from_node_id: str, from_port: str, 
        to_node_id: str, to_port: str) -> tuple[Connection | None, str]:
    """
    Προσθέτει ένα connection.
    Returns: Connection αν επιτυχία, None αν υπάρχει ήδη.
    """
    # Έλεγχος για duplicate (ίδια ακριβώς σύνδεση)
    for conn in self.connections:
        if (conn.from_node_id == from_node_id and 
            conn.from_port == from_port and
            conn.to_node_id == to_node_id and 
            conn.to_port == to_port):
            return None, "Connection already exists"
    
    # Δημιούργησε το connection
    connection = Connection(from_node_id, from_port, to_node_id, to_port)
    self.connections.append(connection)
    return connection, ""

    def remove(self, connection: Connection) -> bool:
    """Αφαιρεί ένα connection. Returns True αν βρέθηκε."""
        if connection in self.connections:
            self.connections.remove(connection)
            return True
        return False
    
    def get_connections_from(self, node_id: str) -> list[Connection]:
        """Όλα τα connections που ξεκινάνε από ένα node."""
        return [c for c in self.connections if c.from_node_id == node_id]

    def get_connections_to(self, node_id: str) -> list[Connection]:
        """Όλα τα connections που καταλήγουν σε ένα node."""
        return [c for c in self.connections if c.to_node_id == node_id]
    
    def validate(self, from_port: Port, to_port: Port) -> tuple[bool, str]:
        """
        Ελέγχει αν επιτρέπεται η σύνδεση.
        Returns: (True, "") αν OK, (False, error_message) αν όχι.
        """
        # Rule 1: Output → Input only
        if from_port.is_input:
            return False, "Cannot connect from an input port"
        if not to_port.is_input:
            return False, "Cannot connect to an output port"
        
        # Rule 2: Same type OR one is ANY
        if (from_port.port_type != to_port.port_type and 
            from_port.port_type != PortType.ANY and 
            to_port.port_type != PortType.ANY):
            return False, f"Type mismatch: {from_port.port_type} → {to_port.port_type}"
        
        return True, ""
    
    def has_cycle(self, from_node_id: str, to_node_id: str) -> bool:
        """
        Ελέγχει αν η σύνδεση θα δημιουργήσει κύκλο.
        TODO: Υλοποίηση αργότερα
        """
        pass  # Για τώρα επιτρέπουμε τα πάντα