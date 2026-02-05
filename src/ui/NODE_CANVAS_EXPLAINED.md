# Node Canvas - Explained 📝

Αυτό το αρχείο εξηγεί πώς δουλεύει το `node_canvas.py`.

---

## Τι είναι το Qt Graphics Framework;

Η Qt έχει ένα σύστημα για 2D graphics που αποτελείται από:

```
QGraphicsScene  ← Το "χαρτί" (άπειρος χώρος)
      ↓
QGraphicsView   ← Η "κάμερα" (τι βλέπουμε)
      ↓
QGraphicsItem   ← Τα αντικείμενα (nodes, γραμμές)
```

**Παρόμοια με:**
- Photoshop: Canvas (Scene) + Window (View) + Layers (Items)
- Game Engines: World + Camera + GameObjects

---

## Imports Explained

```python
from PySide6.QtWidgets import (
    QGraphicsScene,       # Ο χώρος που ζωγραφίζουμε
    QGraphicsView,        # Το "παράθυρο" στον χώρο
    QGraphicsRectItem,    # Ορθογώνιο (body του node)
    QGraphicsTextItem,    # Κείμενο (labels)
    QGraphicsEllipseItem, # Κύκλος (ports)
    QGraphicsLineItem,    # Γραμμή (connections)
    QMenu,                # Right-click menu
)
```

---

## Class: NodeWidget

Αυτό είναι η **visual representation** ενός node.

### Τι κάνει:
```
┌──────────────────────┐
│  Image Drop          │  ← Header (QGraphicsRectItem)
├──────────────────────┤
│ ●                ●   │  ← Ports (QGraphicsEllipseItem)
│   images      paths  │  ← Labels (QGraphicsTextItem)
└──────────────────────┘
    ↑ Όλο το κουτί = QGraphicsRectItem
```

### Σημαντικά attributes:

```python
# Χρώματα ανά κατηγορία node
CATEGORY_COLORS = {
    "Input": QColor("#4a9f4a"),   # Πράσινο για Input nodes
    "Filter": QColor("#4a4a9f"),  # Μπλε για Filter nodes
    # ...
}

# Διαστάσεις
WIDTH = 180          # Πλάτος node σε pixels
HEADER_HEIGHT = 30   # Ύψος header
PORT_RADIUS = 8      # Μέγεθος port circles
```

### Flags (πολύ σημαντικά!):

```python
# Αυτά ενεργοποιούν τις δυνατότητες του node
self.setFlag(QGraphicsRectItem.GraphicsItemFlag.ItemIsMovable)
# ↑ Μπορείς να το σύρεις

self.setFlag(QGraphicsRectItem.GraphicsItemFlag.ItemIsSelectable)
# ↑ Μπορείς να το επιλέξεις (click)

self.setFlag(QGraphicsRectItem.GraphicsItemFlag.ItemSendsGeometryChanges)
# ↑ Ενημερώνει όταν αλλάζει θέση (για connections)
```

---

## Class: NodeCanvas

Το **κύριο canvas** που περιέχει όλα τα nodes.

### __init__ - Αρχικοποίηση:

```python
# Δημιουργία scene με μεγάλο χώρο
self.scene = QGraphicsScene(self)
self.scene.setSceneRect(-5000, -5000, 10000, 10000)
#                       ↑ Αρχή X,Y    ↑ Πλάτος, Ύψος
# Δίνει 10000x10000 pixels χώρο για nodes!
```

### Zoom (wheelEvent):

```python
def wheelEvent(self, event: QWheelEvent):
    zoom_factor = 1.15  # Πόσο zoom κάθε scroll
    
    if event.angleDelta().y() > 0:  # Scroll UP
        self.scale(zoom_factor, zoom_factor)  # Zoom IN
    else:  # Scroll DOWN
        self.scale(1 / zoom_factor, 1 / zoom_factor)  # Zoom OUT
```

**Τι είναι το `scale()`?**
- Αλλάζει το μέγεθος όλων στο view
- `scale(2, 2)` = διπλάσιο μέγεθος (zoom in)
- `scale(0.5, 0.5)` = μισό μέγεθος (zoom out)

### Pan (mouse middle button):

```python
def mousePressEvent(self, event):
    if event.button() == Qt.MouseButton.MiddleButton:
        self._pan_start = event.position()  # Αποθηκεύουμε πού πατήσαμε
        
def mouseMoveEvent(self, event):
    if self._pan_start is not None:
        # Υπολογίζουμε πόσο κινήθηκε το mouse
        delta = event.position() - self._pan_start
        
        # Μετακινούμε το view (αντίθετα!)
        self.horizontalScrollBar().setValue(
            self.horizontalScrollBar().value() - delta.x()
        )
```

**Γιατί αντίθετα?**
- Σκέψου: όταν σέρνεις χαρτί προς τα δεξιά, η εικόνα κινείται αριστερά!

---

## Port Colors

```python
port_colors = {
    "image": QColor("#ff9999"),   # Ροζ - για εικόνες
    "text": QColor("#99ff99"),    # Πράσινο - για κείμενο
    "number": QColor("#9999ff"),  # Μπλε - για αριθμούς
    "path": QColor("#ffff99"),    # Κίτρινο - για paths
    "any": QColor("#ffffff"),     # Άσπρο - για οτιδήποτε
}
```

Αυτά τα χρώματα βοηθούν να καταλάβεις τι τύπο δεδομένων δέχεται κάθε port!

---

## Η μέθοδος mapToScene()

Πολύ σημαντική! Μετατρέπει coordinates:

```python
# Mouse position στο widget (view coordinates)
mouse_pos = event.pos()  # π.χ. (150, 200)

# Μετατροπή σε scene coordinates
scene_pos = self.mapToScene(mouse_pos)  # π.χ. (-3500, 1200)
```

**Γιατί χρειάζεται?**
- Το view μπορεί να είναι zoomed/panned
- Πρέπει να ξέρουμε πού στο scene είναι το mouse

---

## TODO: Επόμενα βήματα

1. **Connections** - Γραμμές που συνδέουν ports
2. **Port clicking** - Detect click σε port για να αρχίσει connection
3. **Bezier curves** - Καμπύλες γραμμές αντί για ευθείες
4. **Thumbnails** - Μικρογραφίες εικόνων στα nodes

---

## Ερωτήσεις;

Αν κάτι δεν είναι ξεκάθαρο, ρώτα! 😊
