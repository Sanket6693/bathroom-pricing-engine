"""
Smart Pricing Engine for Bathroom Renovations.
Transforms voice transcripts into structured renovation quotes.
"""
import json
import re
import datetime
from pathlib import Path
from pricing_logic.material_db import MaterialDatabase
from pricing_logic.labor_calc import LaborCalculator
from pricing_logic.vat_rules import VATCalculator


class PricingEngine:
    def __init__(self):
        """Initialize the pricing engine with its component modules."""
        self.material_db = MaterialDatabase()
        self.labor_calc = LaborCalculator()
        self.vat_calc = VATCalculator()
        
        # Feedback memory for price adjustments
        self.feedback_memory = {
            "accepted_quotes": [],
            "rejected_quotes": [],
            "price_adjustments": {}
        }
        
        # Task detection patterns
        self.task_patterns = {
            "Tile Removal": [r"remov.*tile", r"take.*out.*tile", r"demolish.*tile"],
            "Plumbing for Shower": [r"plumbing.*shower", r"shower.*plumbing", r"pipe.*shower"],
            "Toilet Replacement": [r"replace.*toilet", r"toilet.*replace", r"new toilet", r"install.*toilet"],
            "Vanity Installation": [r"vanity", r"sink cabinet", r"bathroom cabinet"],
            "Wall Painting": [r"paint.*wall", r"repaint", r"wall.*paint"],
            "Ceramic Floor Tiling": [r"floor.*tile", r"tile.*floor", r"ceramic.*floor", r"new.*floor.*tile"],
            "Wall Tiling": [r"wall.*tile", r"tile.*wall"]
        }
        
        # Location detection
        self.locations = ["Marseille", "Paris", "Lyon", "Nice", "Bordeaux", 
                          "Toulouse", "Strasbourg", "Lille", "Nantes", "Corsica"]
    
    def extract_room_size(self, transcript):
        """
        Extract room size from transcript.
        
        Args:
            transcript (str): Voice transcript text
            
        Returns:
            float: Room size in square meters
        """
        # Look for patterns like "4m²" or "4 square meters"
        size_patterns = [
            r"(\d+(?:\.\d+)?)m²",
            r"(\d+(?:\.\d+)?) ?m2",
            r"(\d+(?:\.\d+)?) square meters",
            r"(\d+(?:\.\d+)?) sq\.? ?m"
        ]
        
        for pattern in size_patterns:
            match = re.search(pattern, transcript, re.IGNORECASE)
            if match:
                return float(match.group(1))
        
        # Default size if not found
        return 5.0
    
    def extract_location(self, transcript):
        """
        Extract location from transcript.
        
        Args:
            transcript (str): Voice transcript text
            
        Returns:
            str: Location name
        """
        for location in self.locations:
            if location.lower() in transcript.lower():
                return location
        
        # Default location if not found
        return "Marseille"
    
    def extract_budget_type(self, transcript):
        """
        Extract budget type from transcript.
        
        Args:
            transcript (str): Voice transcript text
            
        Returns:
            str: Budget type ('budget', 'standard', or 'premium')
        """
        if any(term in transcript.lower() for term in ["budget", "cheap", "affordable", "cost-conscious", "economical"]):
            return "budget"
        elif any(term in transcript.lower() for term in ["luxury", "high-end", "premium", "top quality"]):
            return "premium"
        else:
            return "standard"
    
    def detect_tasks(self, transcript):
        """
        Detect renovation tasks from transcript.
        
        Args:
            transcript (str): Voice transcript text
            
        Returns:
            list: List of detected tasks
        """
        detected_tasks = []
        
        for task, patterns in self.task_patterns.items():
            for pattern in patterns:
                if re.search(pattern, transcript, re.IGNORECASE):
                    detected_tasks.append(task)
                    break
        
        # If no tasks detected, assume basic renovation
        if not detected_tasks:
            detected_tasks = ["Wall Painting", "Ceramic Floor Tiling"]
        
        return detected_tasks
    
    def calculate_task_price(self, task_name, room_size, budget_type, location):
        """
        Calculate price for a specific task.
        
        Args:
            task_name (str): Name of the task
            room_size (float): Size of the room in square meters
            budget_type (str): Budget type ('budget', 'standard', or 'premium')
            location (str): Location name
            
        Returns:
            dict: Task pricing information
        """
        # Get materials for the task
        materials = self.material_db.get_materials_for_task(task_name, room_size, budget_type, location)
        
        # Calculate labor cost
        labor = self.labor_calc.calculate_labor_cost(task_name, "Bathroom", room_size, location)
        
        # Calculate material subtotal
        material_subtotal = sum(material["total_price"] for material in materials)
        
        # Calculate subtotal before VAT
        subtotal_excl_vat = material_subtotal + labor["total_labor_cost"]
        
        # Apply margin
        margin_percentage = labor["margin_percentage"]
        subtotal_with_margin = subtotal_excl_vat * (1 + margin_percentage)
        
        # Calculate VAT
        vat_rate = labor["vat_rate"]
        vat_amount = subtotal_with_margin * vat_rate
        subtotal_incl_vat = subtotal_with_margin + vat_amount
        
        # Calculate confidence score
        base_confidence = labor["confidence_modifier"]
        # Adjust confidence based on feedback memory (simplified)
        confidence_adjustment = self.feedback_memory["price_adjustments"].get(task_name, 0)
        confidence_score = min(1.0, max(0.1, base_confidence + confidence_adjustment))
        
        # Create task pricing object
        task_pricing = {
            "task_name": task_name,
            "materials": materials,
            "labor": labor,
            "estimated_duration_hours": labor["hours"],
            "vat_rate": vat_rate,
            "subtotal_excl_vat": round(subtotal_with_margin, 2),
            "vat_amount": round(vat_amount, 2),
            "subtotal_incl_vat": round(subtotal_incl_vat, 2),
            "margin_percentage": margin_percentage,
            "confidence_score": confidence_score
        }
        
        return task_pricing
    
    def generate_quote(self, transcript):
        """
        Generate a structured quote from a voice transcript.
        
        Args:
            transcript (str): Voice transcript text
            
        Returns:
            dict: Structured quote
        """
        # Extract information from transcript
        room_size = self.extract_room_size(transcript)
        location = self.extract_location(transcript)
        budget_type = self.extract_budget_type(transcript)
        tasks = self.detect_tasks(transcript)
        
        # Calculate pricing for each task
        task_pricings = []
        total_price_excl_vat = 0
        total_vat = 0
        total_duration_days = 0
        
        for task in tasks:
            task_pricing = self.calculate_task_price(task, room_size, budget_type, location)
            task_pricings.append(task_pricing)
            
            total_price_excl_vat += task_pricing["subtotal_excl_vat"]
            total_vat += task_pricing["vat_amount"]
            total_duration_days += task_pricing["estimated_duration_hours"] / 8  # Assuming 8-hour workdays
        
        # Round duration to nearest half day
        total_duration_days = round(total_duration_days * 2) / 2
        
        # Calculate global confidence score (weighted average)
        if task_pricings:
            global_confidence = sum(t["confidence_score"] * t["subtotal_excl_vat"] for t in task_pricings) / total_price_excl_vat
        else:
            global_confidence = 0.5
        
        # Generate timestamps
        now = datetime.datetime.now()
        valid_until = now + datetime.timedelta(days=30)
        
        # Create the quote structure
        quote = {
            "project_info": {
                "client_location": location,
                "room_size": f"{room_size}m²",
                "budget_type": budget_type
            },
            "quote_summary": {
                "total_price_excl_vat": round(total_price_excl_vat, 2),
                "total_vat": round(total_vat, 2),
                "total_price_incl_vat": round(total_price_excl_vat + total_vat, 2),
                "estimated_duration_days": total_duration_days,
                "global_confidence_score": round(global_confidence, 2)
            },
            "zones": [
                {
                    "zone_name": "Bathroom",
                    "tasks": task_pricings
                }
            ],
            "metadata": {
                "quote_generated_at": now.isoformat(),
                "quote_valid_until": valid_until.isoformat(),
                "quote_version": "1.0",
                "pricing_engine_version": "1.0.0"
            }
        }
        
        return quote
    
    def save_quote(self, quote, output_file=None):
        """
        Save quote to a JSON file.
        
        Args:
            quote (dict): Quote data
            output_file (str, optional): Output file path
            
        Returns:
            str: Path to the saved file
        """
        if output_file is None:
            base_dir = Path(__file__).parent
            output_dir = base_dir / "output"
            output_dir.mkdir(exist_ok=True)
            
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = output_dir / f"quote_{timestamp}.json"
        
        with open(output_file, 'w') as f:
            json.dump(quote, f, indent=2)
        
        return str(output_file)
    
    def update_feedback_memory(self, quote, accepted=True, feedback=None):
        """
        Update feedback memory based on quote acceptance/rejection.
        
        Args:
            quote (dict): Quote data
            accepted (bool): Whether the quote was accepted
            feedback (dict, optional): Additional feedback information
            
        Returns:
            None
        """
        if accepted:
            self.feedback_memory["accepted_quotes"].append({
                "timestamp": datetime.datetime.now().isoformat(),
                "quote_summary": quote["quote_summary"],
                "feedback": feedback
            })
        else:
            self.feedback_memory["rejected_quotes"].append({
                "timestamp": datetime.datetime.now().isoformat(),
                "quote_summary": quote["quote_summary"],
                "feedback": feedback
            })
        
        # Update price adjustments based on feedback
        if feedback and "task_adjustments" in feedback:
            for task, adjustment in feedback["task_adjustments"].items():
                current = self.feedback_memory["price_adjustments"].get(task, 0)
                # Gradually adjust confidence and pricing based on feedback
                self.feedback_memory["price_adjustments"][task] = current + adjustment * 0.1
    
    def save_feedback_memory(self, file_path=None):
        """
        Save feedback memory to a JSON file.
        
        Args:
            file_path (str, optional): Output file path
            
        Returns:
            str: Path to the saved file
        """
        if file_path is None:
            base_dir = Path(__file__).parent
            file_path = base_dir / "data" / "feedback_memory.json"
        
        with open(file_path, 'w') as f:
            json.dump(self.feedback_memory, f, indent=2)
        
        return str(file_path)
    
    def load_feedback_memory(self, file_path=None):
        """
        Load feedback memory from a JSON file.
        
        Args:
            file_path (str, optional): Input file path
            
        Returns:
            bool: Success status
        """
        if file_path is None:
            base_dir = Path(__file__).parent
            file_path = base_dir / "data" / "feedback_memory.json"
        
        try:
            with open(file_path, 'r') as f:
                self.feedback_memory = json.load(f)
            return True
        except (FileNotFoundError, json.JSONDecodeError):
            return False


if __name__ == "__main__":
    # Example usage
    engine = PricingEngine()
    
    # Sample transcript
    transcript = "Client wants to renovate a small 4m² bathroom. They'll remove the old tiles, redo the plumbing for the shower, replace the toilet, install a vanity, repaint the walls, and lay new ceramic floor tiles. Budget-conscious. Located in Marseille."
    
    # Generate quote
    quote = engine.generate_quote(transcript)
    
    # Save quote to file
    output_file = Path(__file__).parent / "output" / "sample_quote.json"
    engine.save_quote(quote, output_file)
    
    print(f"Quote generated and saved to {output_file}")
    print(f"Total price: €{quote['quote_summary']['total_price_incl_vat']:.2f}")
    print(f"Confidence score: {quote['quote_summary']['global_confidence_score']:.2f}")
