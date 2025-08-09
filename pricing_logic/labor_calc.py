"""
Labor Calculation Module for the Smart Pricing Engine.
Handles labor cost calculations based on task requirements.
"""
import csv
import os
from pathlib import Path


class LaborCalculator:
    def __init__(self, templates_file=None):
        """
        Initialize the labor calculator with labor templates.
        
        Args:
            templates_file (str, optional): Path to the labor templates CSV file.
                If None, uses the default path.
        """
        if templates_file is None:
            base_dir = Path(__file__).parent.parent
            templates_file = base_dir / "data" / "price_templates.csv"
        
        self.labor_templates = self._load_templates(templates_file)
        self.location_modifiers = {
            "Marseille": 1.0,
            "Paris": 1.25,
            "Lyon": 1.15,
            "Nice": 1.2,
            "Bordeaux": 1.1,
            "Toulouse": 1.05,
            "Strasbourg": 1.1,
            "Lille": 1.05,
            "Nantes": 1.05
        }
        
        # Complexity modifiers based on room size
        self.complexity_modifiers = {
            "very_small": 1.2,  # < 3m²
            "small": 1.1,       # 3-5m²
            "medium": 1.0,      # 5-8m²
            "large": 0.95,      # 8-12m²
            "very_large": 0.9   # > 12m²
        }
    
    def _load_templates(self, file_path):
        """
        Load labor templates from CSV file.
        
        Args:
            file_path (str): Path to the CSV file
            
        Returns:
            dict: Dictionary of labor templates
        """
        templates = {}
        
        with open(file_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                task_key = f"{row['task']}_{row['zone']}"
                templates[task_key] = {
                    'base_labor_hours': float(row['base_labor_hours']),
                    'labor_rate_per_hour': float(row['labor_rate_per_hour']),
                    'margin_percentage': float(row['margin_percentage']),
                    'vat_rate': float(row['vat_rate']),
                    'confidence_modifier': float(row['confidence_modifier'])
                }
        
        return templates
    
    def get_room_complexity(self, room_size):
        """
        Determine room complexity based on size.
        
        Args:
            room_size (float): Size of the room in square meters
            
        Returns:
            str: Complexity category
        """
        if room_size < 3:
            return "very_small"
        elif room_size < 5:
            return "small"
        elif room_size < 8:
            return "medium"
        elif room_size < 12:
            return "large"
        else:
            return "very_large"
    
    def calculate_labor_cost(self, task_name, zone_name, room_size, location="Marseille"):
        """
        Calculate labor cost for a specific task.
        
        Args:
            task_name (str): Name of the task
            zone_name (str): Zone of the house
            room_size (float): Size of the room in square meters
            location (str): City location for price adjustment
            
        Returns:
            dict: Labor cost information
        """
        task_key = f"{task_name}_{zone_name}"
        
        # Use default template if specific task not found
        if task_key not in self.labor_templates:
            task_key = f"Wall Painting_{zone_name}"  # Use as default
            if task_key not in self.labor_templates:
                raise ValueError(f"No labor template found for {task_name} in {zone_name}")
        
        template = self.labor_templates[task_key]
        
        # Calculate adjusted labor hours based on room size
        complexity = self.get_room_complexity(room_size)
        complexity_modifier = self.complexity_modifiers[complexity]
        
        # Calculate adjusted labor rate based on location
        location_modifier = self.location_modifiers.get(location, 1.0)
        
        # Calculate final labor cost
        base_hours = template['base_labor_hours']
        adjusted_hours = base_hours * room_size * complexity_modifier
        
        # Round hours to nearest half hour
        adjusted_hours = round(adjusted_hours * 2) / 2
        
        hourly_rate = template['labor_rate_per_hour'] * location_modifier
        total_labor_cost = adjusted_hours * hourly_rate
        
        return {
            "hours": adjusted_hours,
            "rate_per_hour": hourly_rate,
            "total_labor_cost": total_labor_cost,
            "margin_percentage": template['margin_percentage'],
            "vat_rate": template['vat_rate'],
            "confidence_modifier": template['confidence_modifier']
        }


if __name__ == "__main__":
    # Simple test
    calculator = LaborCalculator()
    print(calculator.calculate_labor_cost("Wall Painting", "Bathroom", 4.0, "Marseille"))
