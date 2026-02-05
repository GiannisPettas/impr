"""
Node Registry - Αυτόματη ανακάλυψη και εγγραφή nodes
====================================================

Αυτό το module σκανάρει φακέλους και βρίσκει αυτόματα
όλα τα node classes που κάνουν extend το BaseNode.
"""

import importlib        # Για να κάνεις import modules δυναμικά
import pkgutil          # Για να σκανάρεις φακέλους για modules
import inspect          # Για να βρεις classes μέσα σε module
from pathlib import Path


class NodeRegistry:
    """
    Registry που κρατάει όλα τα διαθέσιμα node types.
    
    Χρήση:
        NodeRegistry.discover("src.nodes")      # Σκανάρει τον φάκελο
        all_nodes = NodeRegistry.get_all()       # Παίρνει όλα τα nodes
        input_nodes = NodeRegistry.get_by_category("Input")
    """
    
    _nodes = {}  # name -> class
    
    @classmethod
    def register(cls, node_class):
        """Εγγράφει ένα node στο registry"""
        import re
        
        name = node_class.name
        category = node_class.category
        
        # Validate name format: lowercase, no spaces, a-z 0-9 _ only
        if not re.match(r'^[a-z0-9_]+$', name):
            print(f"  ❌ Invalid name '{name}': must be lowercase, a-z 0-9 _ only")
            return
        
        # Validate category format: same rules as name
        if not re.match(r'^[a-z0-9_]+$', category):
            print(f"  ❌ Invalid category '{category}': must be lowercase, a-z 0-9 _ only")
            return
        
        # Check για duplicate
        if cls.exists(name):
            print(f"  ⚠️ Duplicate: {name} - skipping")
            return
        
        # Register!
        cls._nodes[name] = node_class
        print(f"  ✓ Registered: {name} → \"{node_class.ui_name}\" [{category}]")
    
    @classmethod
    def get_all(cls):
        """Επιστρέφει όλα τα registered nodes"""
        return cls._nodes
    
    @classmethod
    def get_by_category(cls, category):
        """Επιστρέφει nodes μιας κατηγορίας"""
        return {k: v for k, v in cls._nodes.items() if v.category == category}
    
    @classmethod
    def get_categories(cls):
        """Επιστρέφει λίστα με όλες τις κατηγορίες"""
        return list(set(node.category for node in cls._nodes.values()))
    
    @classmethod
    def exists(cls, name: str) -> bool:
        """Ελέγχει αν υπάρχει ήδη node με αυτό το όνομα"""
        return name in cls._nodes

    @classmethod
    def discover(cls, package_name: str):
        """
        Σκανάρει ένα package και βρίσκει όλα τα nodes.
        
        Args:
            package_name: Το όνομα του package (π.χ. "src.nodes")
        
        Πώς δουλεύει:
        1. Κάνει import το package
        2. Βρίσκει όλα τα modules μέσα (input.py, filters.py, κλπ)
        3. Για κάθε module, βρίσκει τις classes που είναι BaseNode
        4. Τις εγγράφει στο registry
        """
        # Import το BaseNode για να μπορούμε να ελέγξουμε subclass
        from src.core.node import BaseNode
        
        print(f"🔍 Discovering nodes in {package_name}...")
        
        # Βήμα 1: Import το package
        try:
            package = importlib.import_module(package_name)
        except ImportError as e:
            print(f"  ❌ Could not import {package_name}: {e}")
            return
        
        # Βήμα 2: Βρες το path του package στο filesystem
        package_path = Path(package.__file__).parent
        
        # Βήμα 3: Σκάναρε όλα τα modules μέσα στο package
        for module_info in pkgutil.iter_modules([str(package_path)]):
            # module_info.name = "input", "filters", κλπ
            module_name = f"{package_name}.{module_info.name}"
            
            try:
                # Βήμα 4: Import το module
                module = importlib.import_module(module_name)
                
                # Βήμα 5: Βρες όλες τις classes μέσα
                for name, obj in inspect.getmembers(module, inspect.isclass):
                    # Έλεγξε αν είναι subclass του BaseNode
                    # και όχι το ίδιο το BaseNode
                    if (issubclass(obj, BaseNode) 
                        and obj is not BaseNode
                        and obj.__module__ == module_name):  # Μόνο classes ορισμένες σε αυτό το module
                        cls.register(obj)
                        
            except ImportError as e:
                print(f"  ❌ Could not import {module_name}: {e}")
        
        print(f"✅ Found {len(cls._nodes)} nodes total")