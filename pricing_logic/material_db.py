"""
Material Database Module for the Smart Pricing Engine.
Handles material cost calculations based on project requirements.
"""
import json
import os
from pathlib import Path


class MaterialDatabase:
    def __init__(self, materials_file=None):
        """
        Initialize the material database from a JSON file.
        
        Args:
            materials_file (str, optional): Path to the materials JSON file.
                If None, uses the default path.
        """
        if materials_file is None:
            base_dir = Path(__file__).parent.parent
            materials_file = base_dir / "data" / "materials.json"
        
        with open(materials_file, 'r') as f:
            self.materials_data = json.load(f)
    
    def get_material_price(self, zone, category, item, quality="budget", location="Marseille"):
        """
        Get the price of a specific material.
        
        Args:
            zone (str): Zone of the house (e.g., 'bathroom')
            category (str): Category of material (e.g., 'tiles', 'fixtures')
            item (str): Specific item (e.g., 'ceramic_floor', 'toilet')
            quality (str): Quality level ('budget', 'standard', 'premium')
            location (str): City location for price adjustment
            
        Returns:
            dict: Price information including unit price and unit type
        """
        try:
            material_info = self.materials_data[zone][category][item][quality]
            location_multiplier = self.get_location_multiplier(location)
            
            # Apply location multiplier to price
            if "price" in material_info:
                material_info["price"] *= location_multiplier
            elif "price_per_sqm" in material_info:
                material_info["price_per_sqm"] *= location_multiplier
            elif "price_per_liter" in material_info:
                material_info["price_per_liter"] *= location_multiplier
                
            return material_info
        except KeyError:
            raise ValueError(f"Material not found: {zone}/{category}/{item}/{quality}")
    
    def get_location_multiplier(self, location):
        """
        Get the price multiplier for a specific location.
        
        Args:
            location (str): City name
            
        Returns:
            float: Price multiplier for the location (default: 1.0)
        """
        try:
            return self.materials_data["location_multipliers"].get(location, 1.0)
        except KeyError:
            return 1.0
    
    def calculate_material_cost(self, zone, category, item, quality, quantity, location="Marseille"):
        """
        Calculate the total cost for a material based on quantity.
        
        Args:
            zone (str): Zone of the house
            category (str): Category of material
            item (str): Specific item
            quality (str): Quality level
            quantity (float): Quantity needed
            location (str): City location
            
        Returns:
            dict: Cost information including total price and unit details
        """
        material_info = self.get_material_price(zone, category, item, quality, location)
        
        if "price" in material_info:
            unit_price = material_info["price"]
            unit = material_info["unit"]
            total_price = unit_price * quantity
        elif "price_per_sqm" in material_info:
            unit_price = material_info["price_per_sqm"]
            unit = material_info["unit"]
            total_price = unit_price * quantity
        elif "price_per_liter" in material_info:
            unit_price = material_info["price_per_liter"]
            unit = material_info["unit"]
            total_price = unit_price * quantity
        else:
            raise ValueError(f"Unknown price format for {zone}/{category}/{item}/{quality}")
        
        return {
            "name": f"{quality.capitalize()} {item.replace('_', ' ')}",
            "quantity": quantity,
            "unit": unit,
            "unit_price": unit_price,
            "total_price": total_price
        }
    
    def get_materials_for_task(self, task_name, room_size, quality="budget", location="Marseille"):
        """
        Get a list of required materials for a specific task.
        
        Args:
            task_name (str): Name of the task
            room_size (float): Size of the room in square meters
            quality (str): Quality level
            location (str): City location
            
        Returns:
            list: List of material cost dictionaries
        """
        materials = []
        
        # Map tasks to required materials
        task_materials = {
            "Tile Removal": [],
            "Plumbing for Shower": [
                {"zone": "bathroom", "category": "fixtures", "item": "shower", "quantity": 1},
                {"zone": "bathroom", "category": "plumbing", "item": "pipes_and_fittings", "quantity": 1}
            ],
            "Toilet Replacement": [
                {"zone": "bathroom", "category": "fixtures", "item": "toilet", "quantity": 1}
            ],
            "Vanity Installation": [
                {"zone": "bathroom", "category": "fixtures", "item": "vanity", "quantity": 1}
            ],
            "Wall Painting": [
                {"zone": "bathroom", "category": "finishes", "item": "paint", "quantity": 2},
                {"zone": "bathroom", "category": "finishes", "item": "sealant", "quantity": 1}
            ],
            "Ceramic Floor Tiling": [
                {"zone": "bathroom", "category": "tiles", "item": "ceramic_floor", "quantity": room_size},
                {"zone": "bathroom", "category": "finishes", "item": "grout_and_adhesive", "quantity": 1}
            ],
            "Wall Tiling": [
                {"zone": "bathroom", "category": "tiles", "item": "ceramic_wall", "quantity": room_size * 2.4},
                {"zone": "bathroom", "category": "finishes", "item": "grout_and_adhesive", "quantity": 1}
            ]
        }
        
        if task_name in task_materials:
            for material in task_materials[task_name]:
                try:
                    material_cost = self.calculate_material_cost(
                        material["zone"], 
                        material["category"], 
                        material["item"], 
                        quality, 
                        material["quantity"],
                        location
                    )
                    materials.append(material_cost)
                except ValueError:
                    # Skip materials that aren't found
                    continue
        
        return materials


if __name__ == "__main__":
    # Simple test
    db = MaterialDatabase()
    print(db.get_material_price("bathroom", "tiles", "ceramic_floor", "budget", "Marseille"))
    print(db.calculate_material_cost("bathroom", "tiles", "ceramic_floor", "budget", 4, "Marseille"))
    print(db.get_materials_for_task("Ceramic Floor Tiling", 4, "budget", "Marseille"))
