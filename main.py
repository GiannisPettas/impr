"""
Impr - Image Processing Workflow App
=====================================

Entry point για την εφαρμογή.

Τι κάνει αυτό το αρχείο:
1. Δημιουργεί την Qt application
2. Φτιάχνει το main window
3. Ξεκινάει το event loop (που περιμένει τα clicks/actions του χρήστη)
"""

import sys

# PySide6 είναι το Qt for Python - μας δίνει UI components
from PySide6.QtWidgets import QApplication

# Το δικό μας main window (θα το φτιάξουμε τώρα)
from src.ui.main_window import MainWindow


def main():
    """Η κύρια συνάρτηση που τρέχει την εφαρμογή"""
    
    # === Node Discovery ===
    # Πρώτα σκανάρουμε τους φακέλους για nodes
    from src.core.registry import NodeRegistry
    NodeRegistry.discover("src.nodes")   # Built-in nodes
    # NodeRegistry.discover("plugins")   # User plugins (TODO)
    
    # Κάθε Qt app χρειάζεται ένα QApplication object
    # Αυτό διαχειρίζεται settings, event loop, κλπ
    app = QApplication(sys.argv)
    
    # Δημιουργούμε το κύριο παράθυρο
    window = MainWindow()
    window.show()  # Το κάνουμε visible
    
    # Ξεκινάει το event loop - η app τρέχει μέχρι να κλείσει ο χρήστης
    # exec() επιστρέφει exit code όταν κλείσει η app
    sys.exit(app.exec())


# Αυτό τρέχει μόνο αν εκτελέσεις python main.py directly
if __name__ == "__main__":
    main()
