"""
Main Window - Το κύριο παράθυρο της εφαρμογής
==============================================

Αυτό είναι το "shell" της εφαρμογής. Περιέχει:
- Menu bar (File, Edit, κλπ)
- Toolbar με κουμπιά
- Το κεντρικό canvas (που θα βάλουμε τα nodes αργότερα)
- Status bar για μηνύματα
"""

from PySide6.QtWidgets import (
    QMainWindow,      # Base class για main windows
    QWidget,          # Generic widget container
    QVBoxLayout,      # Vertical layout manager
    QLabel,           # Text/image display
)
from PySide6.QtCore import Qt  # Constants όπως alignment


class MainWindow(QMainWindow):
    """
    Το κύριο παράθυρο της εφαρμογής.
    
    QMainWindow μας δίνει:
    - Menu bar (πάνω)
    - Toolbars
    - Central widget (κέντρο)
    - Status bar (κάτω)
    - Dock widgets (πλαϊνά panels)
    """
    
    def __init__(self):
        # Πάντα καλούμε τον parent constructor πρώτα
        super().__init__()
        
        # Ρυθμίζουμε το παράθυρο
        self.setWindowTitle("Impr - Image Processing Workflow")
        self.setMinimumSize(1200, 800)  # Minimum size σε pixels
        
        # Φτιάχνουμε το UI
        self._setup_ui()
        self._setup_menubar()
        self._setup_statusbar()
    
    def _setup_ui(self):
        """Στήνει το κεντρικό UI"""
        
        # Το central widget είναι το κύριο περιεχόμενο
        central = QWidget()
        self.setCentralWidget(central)
        
        # Layout = πώς τοποθετούνται τα widgets μέσα
        # QVBoxLayout = vertical (πάνω προς κάτω)
        layout = QVBoxLayout(central)
        
        # Προσωρινό placeholder - θα γίνει το node canvas
        placeholder = QLabel("🎨 Node Canvas θα μπει εδώ!")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        placeholder.setStyleSheet("""
            QLabel {
                font-size: 24px;
                color: #666;
                background-color: #1a1a2e;
                border: 2px dashed #333;
                border-radius: 10px;
                padding: 50px;
            }
        """)
        layout.addWidget(placeholder)
    
    def _setup_menubar(self):
        """Στήνει το menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("&File")
        file_menu.addAction("New Workflow")
        file_menu.addAction("Open Workflow...")
        file_menu.addAction("Save Workflow")
        file_menu.addSeparator()
        file_menu.addAction("Exit")
        
        # Edit menu
        edit_menu = menubar.addMenu("&Edit")
        edit_menu.addAction("Undo")
        edit_menu.addAction("Redo")
        
        # Help menu
        help_menu = menubar.addMenu("&Help")
        help_menu.addAction("About")
    
    def _setup_statusbar(self):
        """Στήνει το status bar"""
        self.statusBar().showMessage("Ready - Drag images to start")
