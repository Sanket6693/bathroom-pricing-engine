"""
Test script for the Smart Pricing Engine.
"""
import sys
import os
import json
from pathlib import Path

# Add parent directory to path to import modules
sys.path.append(str(Path(__file__).parent.parent))

from pricing_engine import PricingEngine
from pricing_logic.material_db import MaterialDatabase
from pricing_logic.labor_calc import LaborCalculator
from pricing_logic.vat_rules import VATCalculator


def test_material_db():
    """Test the material database module."""
    print("\n=== Testing Material Database ===")
    db = MaterialDatabase()
    
    # Test getting material price
    print("Testing get_material_price:")
    price_info = db.get_material_price("bathroom", "tiles", "ceramic_floor", "budget", "Marseille")
    print(f"  Ceramic floor tile price: {price_info}")
    
    # Test calculating material cost
    print("\nTesting calculate_material_cost:")
    cost_info = db.calculate_material_cost("bathroom", "tiles", "ceramic_floor", "budget", 4, "Marseille")
    print(f"  Cost for 4m² of ceramic floor tiles: {cost_info}")
    
    # Test location multiplier
    print("\nTesting location multiplier:")
    paris_price = db.get_material_price("bathroom", "tiles", "ceramic_floor", "budget", "Paris")
    marseille_price = db.get_material_price("bathroom", "tiles", "ceramic_floor", "budget", "Marseille")
    print(f"  Paris price: {paris_price}")
    print(f"  Marseille price: {marseille_price}")
    
    # Test getting materials for a task
    print("\nTesting get_materials_for_task:")
    materials = db.get_materials_for_task("Ceramic Floor Tiling", 4, "budget", "Marseille")
    print(f"  Materials for Ceramic Floor Tiling: {materials}")
    
    return True


def test_labor_calc():
    """Test the labor calculator module."""
    print("\n=== Testing Labor Calculator ===")
    calc = LaborCalculator()
    
    # Test calculating labor cost
    print("Testing calculate_labor_cost:")
    labor_cost = calc.calculate_labor_cost("Wall Painting", "Bathroom", 4.0, "Marseille")
    print(f"  Labor cost for Wall Painting: {labor_cost}")
    
    # Test room complexity
    print("\nTesting room complexity:")
    small_room = calc.calculate_labor_cost("Wall Painting", "Bathroom", 3.0, "Marseille")
    large_room = calc.calculate_labor_cost("Wall Painting", "Bathroom", 10.0, "Marseille")
    print(f"  Small room (3m²): {small_room['hours']} hours")
    print(f"  Large room (10m²): {large_room['hours']} hours")
    
    # Test location modifier
    print("\nTesting location modifier:")
    marseille_cost = calc.calculate_labor_cost("Wall Painting", "Bathroom", 4.0, "Marseille")
    paris_cost = calc.calculate_labor_cost("Wall Painting", "Bathroom", 4.0, "Paris")
    print(f"  Marseille hourly rate: {marseille_cost['rate_per_hour']}")
    print(f"  Paris hourly rate: {paris_cost['rate_per_hour']}")
    
    return True


def test_vat_calc():
    """Test the VAT calculator module."""
    print("\n=== Testing VAT Calculator ===")
    calc = VATCalculator()
    
    # Test getting VAT rate
    print("Testing get_vat_rate:")
    standard_rate = calc.get_vat_rate("Wall Painting")
    labor_rate = calc.get_vat_rate("Wall Painting", "labor")
    materials_rate = calc.get_vat_rate("Wall Painting", "materials")
    print(f"  Standard rate: {standard_rate}")
    print(f"  Labor rate: {labor_rate}")
    print(f"  Materials rate: {materials_rate}")
    
    # Test calculating VAT
    print("\nTesting calculate_vat:")
    vat_info = calc.calculate_vat(100.0, "Wall Painting")
    print(f"  VAT on €100: {vat_info}")
    
    # Test regional exceptions
    print("\nTesting regional exceptions:")
    corsica_rate = calc.get_vat_rate("Wall Painting", region="Corsica")
    print(f"  Corsica rate: {corsica_rate}")
    
    return True


def test_pricing_engine():
    """Test the main pricing engine."""
    print("\n=== Testing Pricing Engine ===")
    engine = PricingEngine()
    
    # Test transcript parsing
    transcript = "Client wants to renovate a small 4m² bathroom. They'll remove the old tiles, redo the plumbing for the shower, replace the toilet, install a vanity, repaint the walls, and lay new ceramic floor tiles. Budget-conscious. Located in Marseille."
    
    print("Testing information extraction:")
    room_size = engine.extract_room_size(transcript)
    location = engine.extract_location(transcript)
    budget_type = engine.extract_budget_type(transcript)
    tasks = engine.detect_tasks(transcript)
    
    print(f"  Room size: {room_size}m²")
    print(f"  Location: {location}")
    print(f"  Budget type: {budget_type}")
    print(f"  Detected tasks: {tasks}")
    
    # Test quote generation
    print("\nTesting quote generation:")
    quote = engine.generate_quote(transcript)
    print(f"  Total price: €{quote['quote_summary']['total_price_incl_vat']:.2f}")
    print(f"  Duration: {quote['quote_summary']['estimated_duration_days']} days")
    print(f"  Confidence: {quote['quote_summary']['global_confidence_score']:.2f}")
    
    # Test saving quote
    print("\nTesting quote saving:")
    output_file = Path(__file__).parent.parent / "output" / "test_quote.json"
    saved_path = engine.save_quote(quote, output_file)
    print(f"  Quote saved to: {saved_path}")
    
    # Test feedback memory
    print("\nTesting feedback memory:")
    engine.update_feedback_memory(quote, accepted=True, feedback={"task_adjustments": {"Wall Painting": 0.05}})
    print(f"  Feedback memory updated")
    
    return True


def run_all_tests():
    """Run all tests."""
    tests = [
        test_material_db,
        test_labor_calc,
        test_vat_calc,
        test_pricing_engine
    ]
    
    all_passed = True
    for test in tests:
        try:
            result = test()
            all_passed = all_passed and result
        except Exception as e:
            print(f"Error in {test.__name__}: {e}")
            all_passed = False
    
    if all_passed:
        print("\n✅ All tests passed!")
    else:
        print("\n❌ Some tests failed!")


if __name__ == "__main__":
    run_all_tests()
