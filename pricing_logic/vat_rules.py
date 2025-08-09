"""
VAT Rules Module for the Smart Pricing Engine.
Handles VAT calculations based on task type and location.
"""


class VATCalculator:
    def __init__(self):
        """
        Initialize the VAT calculator with standard VAT rates.
        """
        # Standard VAT rates for different task types in France
        self.standard_rates = {
            "labor": 0.10,  # 10% for labor in home renovation (reduced rate)
            "materials": 0.20,  # 20% standard rate for materials
            "combined": 0.10,  # 10% for combined labor and materials in renovation
        }
        
        # Special VAT rates for specific tasks
        self.task_specific_rates = {
            "Tile Removal": 0.10,
            "Plumbing for Shower": 0.10,
            "Toilet Replacement": 0.10,
            "Vanity Installation": 0.10,
            "Wall Painting": 0.10,
            "Ceramic Floor Tiling": 0.10,
            "Wall Tiling": 0.10,
            "Waterproofing": 0.10,
            "Energy Efficiency Improvements": 0.055  # 5.5% for energy efficiency improvements
        }
        
        # Regional VAT exceptions (if any)
        self.regional_exceptions = {
            "Corsica": {
                "standard": 0.20,
                "reduced": 0.10,
                "super_reduced": 0.021  # 2.1% super-reduced rate in Corsica
            }
        }
    
    def get_vat_rate(self, task_name, task_type="combined", region=None):
        """
        Get the appropriate VAT rate for a task.
        
        Args:
            task_name (str): Name of the task
            task_type (str): Type of task ('labor', 'materials', or 'combined')
            region (str, optional): Special region for VAT exceptions
            
        Returns:
            float: VAT rate as a decimal
        """
        # Check for regional exceptions first
        if region and region in self.regional_exceptions:
            if task_type == "labor":
                return self.regional_exceptions[region]["reduced"]
            elif task_type == "materials":
                return self.regional_exceptions[region]["standard"]
            else:  # combined
                return self.regional_exceptions[region]["reduced"]
        
        # Check for task-specific rates
        if task_name in self.task_specific_rates:
            return self.task_specific_rates[task_name]
        
        # Fall back to standard rates
        return self.standard_rates.get(task_type, 0.20)  # Default to standard rate if type not found
    
    def calculate_vat(self, amount, task_name, task_type="combined", region=None):
        """
        Calculate VAT amount for a given price.
        
        Args:
            amount (float): Pre-VAT amount
            task_name (str): Name of the task
            task_type (str): Type of task ('labor', 'materials', or 'combined')
            region (str, optional): Special region for VAT exceptions
            
        Returns:
            dict: VAT information including rate and amount
        """
        vat_rate = self.get_vat_rate(task_name, task_type, region)
        vat_amount = amount * vat_rate
        
        return {
            "vat_rate": vat_rate,
            "vat_amount": vat_amount,
            "total_with_vat": amount + vat_amount
        }


if __name__ == "__main__":
    # Simple test
    calculator = VATCalculator()
    print(calculator.get_vat_rate("Wall Painting"))
    print(calculator.calculate_vat(100.0, "Wall Painting"))
