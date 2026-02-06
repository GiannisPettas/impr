"""
Node Canvas - Το Blueprint-style editor
========================================

Εδώ ζωγραφίζουμε τα nodes και τις συνδέσεις τους.

Χρησιμοποιούμε Qt Graphics Framework:
- QGraphicsScene: Το "χαρτί" που ζωγραφίζουμε
- QGraphicsView: Το "παράθυρο" που βλέπουμε το χαρτί
- QGraphicsItem: Κάθε αντικείμενο (node, connection line)

Αυτό μας δίνει:
- Pan (drag το background)
- Zoom (scroll wheel)
- Drag nodes
- Draw connections
"""

from PySide6.QtWidgets import (
    QGraphicsScene,
    QGraphicsView,
    QGraphicsRectItem,
    QGraphicsTextItem,
    QGraphicsEllipseItem,
    QGraphicsLineItem,
    QMenu,
)
from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import (
    QBrush, 
    QPen, 
    QColor, 
    QPainter,
    QWheelEvent,
    QMouseEvent,
    QFont,
)


class NodeWidget(QGraphicsRectItem):
    """
    Ένα visual representation ενός node στο canvas.
    
    Αυτό είναι το "κουτάκι" που βλέπεις και σέρνεις.
    Περιέχει:
    - Header με το όνομα
    - Input ports (αριστερά)
    - Output ports (δεξιά)
    """
    
    # Χρώματα ανά κατηγορία (lowercase!)
    CATEGORY_COLORS = {
        "input": QColor("#4a9f4a"),      # Πράσινο
        "filter": QColor("#4a4a9f"),     # Μπλε
        "condition": QColor("#9f9f4a"),  # Κίτρινο
        "output": QColor("#9f4a4a"),     # Κόκκινο
        "general": QColor("#6a6a6a"),    # Γκρι (default)
    }
    
    # Διαστάσεις
    WIDTH = 180
    HEADER_HEIGHT = 30
    PORT_RADIUS = 8
    PORT_SPACING = 25
    
    def __init__(self, node, x: float = 0, y: float = 0):
        """
        Args:
            node: Το BaseNode object που αντιπροσωπεύει
            x, y: Αρχική θέση
        """
        # Υπολογισμός ύψους βάσει αριθμού ports
        max_ports = max(len(node.inputs), len(node.outputs), 1)
        height = self.HEADER_HEIGHT + max_ports * self.PORT_SPACING + 10
        
        super().__init__(0, 0, self.WIDTH, height)
        
        self.node = node
        self.setPos(x, y)
        
        # Κάνουμε το node draggable και selectable
        self.setFlag(QGraphicsRectItem.GraphicsItemFlag.ItemIsMovable)
        self.setFlag(QGraphicsRectItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsRectItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        self.setFlag(QGraphicsRectItem.GraphicsItemFlag.ItemClipsChildrenToShape, False)
        
        # Styling
        color = self.CATEGORY_COLORS.get(node.category, self.CATEGORY_COLORS["general"])
        self.setBrush(QBrush(QColor("#2d2d3d")))  # Body color
        self.setPen(QPen(color, 2))  # Border
        
        # Header - χρησιμοποιούμε ui_name για display
        self._create_header(node.ui_name, color)
        
        # Ports
        self.port_items = {}  # port_name -> QGraphicsEllipseItem
        self._create_ports()
    
    def _create_header(self, text: str, color: QColor):
        """Δημιουργεί το header με το όνομα του node"""
        # Background του header
        header = QGraphicsRectItem(0, 0, self.WIDTH, self.HEADER_HEIGHT, self)
        header.setBrush(QBrush(color))
        header.setPen(QPen(Qt.PenStyle.NoPen))
        header.setZValue(0)
        

        self.header_label = QGraphicsTextItem(text, header)  # parent = header
        self.header_label.setDefaultTextColor(QColor("white"))
        self.header_label.setFont(QFont("Arial", 12))
        self.header_label.setPos(10, 3)
        self.header_label.setZValue(1)
    
    def _create_ports(self):
        """Δημιουργεί τα port circles"""
        y_start = self.HEADER_HEIGHT + 15
        
        # Input ports (αριστερά)
        for i, port in enumerate(self.node.inputs):
            y = y_start + i * self.PORT_SPACING
            self._create_port_item(port, 0, y, is_input=True)
        
        # Output ports (δεξιά)
        for i, port in enumerate(self.node.outputs):
            y = y_start + i * self.PORT_SPACING
            self._create_port_item(port, self.WIDTH, y, is_input=False)
    
    def _create_port_item(self, port, x: float, y: float, is_input: bool):
        """Δημιουργεί ένα μόνο port (κύκλος + label)"""
        # Ο κύκλος του port
        circle = QGraphicsEllipseItem(
            x - self.PORT_RADIUS,
            y - self.PORT_RADIUS,
            self.PORT_RADIUS * 2,
            self.PORT_RADIUS * 2,
            self
        )
        
        # Χρώμα ανάλογα με τον τύπο
        port_colors = {
            "image": QColor("#ff9999"),   # Ροζ
            "text": QColor("#99ff99"),    # Πράσινο
            "number": QColor("#9999ff"),  # Μπλε
            "path": QColor("#ffff99"),    # Κίτρινο
            "any": QColor("#ffffff"),     # Άσπρο
        }
        color = port_colors.get(port.port_type.value, QColor("#ffffff"))
        circle.setBrush(QBrush(color))
        circle.setPen(QPen(QColor("white"), 1))
        
        # Label
        label = QGraphicsTextItem(port.name, self)
        label.setDefaultTextColor(QColor("#cccccc"))
        if is_input:
            label.setPos(x + 12, y - 10)
        else:
            # Δεξιά στοίχιση για outputs
            label.setPos(x - 60, y - 10)
        
        self.port_items[port.name] = circle
    
    def get_port_position(self, port_name: str) -> QPointF:
        """Επιστρέφει την θέση ενός port σε scene coordinates"""
        if port_name in self.port_items:
            item = self.port_items[port_name]
            center = item.rect().center()
            return self.mapToScene(center)
        return QPointF()
    
    def itemChange(self, change, value):
        """Καλείται όταν αλλάζει κάτι (π.χ. position)"""
        if change == QGraphicsRectItem.GraphicsItemChange.ItemPositionChange:
            # Ενημέρωσε το node object
            self.node.x = value.x()
            self.node.y = value.y()
        return super().itemChange(change, value)


class NodeCanvas(QGraphicsView):
    """
    Το κύριο canvas όπου εμφανίζονται και διαχειρίζονται τα nodes.
    
    Features:
    - Pan: Middle mouse button ή Space + drag
    - Zoom: Mouse wheel
    - Add nodes: Right-click menu
    - Drag nodes: Left click + drag
    - Connections: TODO
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Δημιουργία scene
        self.scene = QGraphicsScene(self)
        self.scene.setSceneRect(-5000, -5000, 10000, 10000)  # Μεγάλος χώρος
        self.setScene(self.scene)
        
        # Settings
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.FullViewportUpdate)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setDragMode(QGraphicsView.DragMode.NoDrag)
        
        # State
        self._pan_start = None
        self._zoom = 1.0
        self.node_widgets: list[NodeWidget] = []
        
        # Styling
        self.setStyleSheet("background-color: #1a1a2e; border: none;")
        self._draw_grid()
    
    def _draw_grid(self):
        """Ζωγραφίζει ένα grid στο background"""
        # Θα το κάνουμε με custom paint αργότερα
        # Για τώρα, απλό background
        self.scene.setBackgroundBrush(QBrush(QColor("#1a1a2e")))
    
    def add_node(self, node, x: float = None, y: float = None):
        """
        Προσθέτει ένα node στο canvas.
        
        Args:
            node: BaseNode instance
            x, y: Position (αν δεν δοθεί, στο κέντρο της view)
        """
        if x is None or y is None:
            # Κέντρο του viewport
            center = self.mapToScene(self.viewport().rect().center())
            x = center.x()
            y = center.y()
        
        widget = NodeWidget(node, x, y)
        self.scene.addItem(widget)
        self.node_widgets.append(widget)
        
        return widget
    
    # === Mouse Events ===
    
    def wheelEvent(self, event: QWheelEvent):
        """Zoom με το mouse wheel"""
        zoom_factor = 1.15
        
        if event.angleDelta().y() > 0:
            # Zoom in
            if self._zoom < 3.0:  # Max zoom
                self.scale(zoom_factor, zoom_factor)
                self._zoom *= zoom_factor
        else:
            # Zoom out
            if self._zoom > 0.3:  # Min zoom
                self.scale(1 / zoom_factor, 1 / zoom_factor)
                self._zoom /= zoom_factor
    
    def mousePressEvent(self, event: QMouseEvent):
        """Handle mouse press για pan"""
        if event.button() == Qt.MouseButton.MiddleButton:
            # Start pan
            self._pan_start = event.position()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
        else:
            super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event: QMouseEvent):
        """Handle mouse move για pan"""
        if self._pan_start is not None:
            # Pan
            delta = event.position() - self._pan_start
            self._pan_start = event.position()
            
            self.horizontalScrollBar().setValue(
                int(self.horizontalScrollBar().value() - delta.x())
            )
            self.verticalScrollBar().setValue(
                int(self.verticalScrollBar().value() - delta.y())
            )
        else:
            super().mouseMoveEvent(event)
    
    def mouseReleaseEvent(self, event: QMouseEvent):
        """Handle mouse release"""
        if event.button() == Qt.MouseButton.MiddleButton:
            self._pan_start = None
            self.setCursor(Qt.CursorShape.ArrowCursor)
        else:
            super().mouseReleaseEvent(event)
    
    def contextMenuEvent(self, event):
        """Right-click menu για προσθήκη nodes - ΔΥΝΑΜΙΚΟ από registry!"""
        from src.core.registry import NodeRegistry
        
        menu = QMenu(self)
        
        # Πάρε όλες τις κατηγορίες από το registry
        categories = NodeRegistry.get_categories()
        
        # Emojis για κάθε κατηγορία (lowercase keys!)
        category_icons = {
            "input": "📥",
            "filter": "🎨",
            "condition": "🔀",
            "output": "📤",
        }
        
        # Δημιούργησε submenu για κάθε κατηγορία
        for category in sorted(categories):
            icon = category_icons.get(category, "📦")
            # Display με title case (input → Input)
            submenu = menu.addMenu(f"{icon} {category.title()}")
            
            # Πρόσθεσε τα nodes αυτής της κατηγορίας
            nodes = NodeRegistry.get_by_category(category)
            for node_name, node_class in nodes.items():
                # Χρησιμοποιούμε ui_name για display, name για internal
                submenu.addAction(
                    node_class.ui_name,  # Display name στο menu
                    lambda checked=False, nc=node_class: self._add_node_at_cursor(nc, event)
                )
        
        # Αν δεν υπάρχουν nodes, δείξε μήνυμα
        if not categories:
            menu.addAction("(No nodes found - run discover first)")
        
        menu.exec(event.globalPos())
    
    def _add_node_at_cursor(self, node_class, event):
        """Προσθέτει node στη θέση του cursor"""
        pos = self.mapToScene(event.pos())
        
        # Δημιούργησε instance του node
        node = node_class()
        
        self.add_node(node, pos.x(), pos.y())

