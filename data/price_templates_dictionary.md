# Price Templates Dictionary

This document explains each column in the `price_templates.csv` file used by the Smart Pricing Engine.

## Column Definitions

| Column Name | Data Type | Description |
|-------------|-----------|-------------|
| task | string | The specific renovation task being performed (e.g., "Tile Removal", "Wall Painting"). This is used to identify the task in the pricing engine and match it with detected tasks from client transcripts. |
| zone | string | The area of the house where the task is performed (e.g., "Bathroom", "Kitchen"). This allows the system to be extended to other rooms beyond bathrooms in the future. |
| base_labor_hours | float | The baseline number of labor hours required per square meter for this task. This base value is multiplied by the room size and adjusted by complexity factors to calculate the total labor hours. |
| labor_rate_per_hour | float | The standard hourly rate charged for labor on this specific task, in euros. Different tasks require different skill levels and therefore have different rates. This rate is adjusted by location multipliers. |
| margin_percentage | float | The profit margin percentage applied to the combined material and labor costs. Expressed as a decimal (e.g., 0.15 = 15%). Higher complexity tasks typically have higher margins to account for risk. |
| vat_rate | float | The Value Added Tax rate applicable to this task, expressed as a decimal (e.g., 0.10 = 10%). Based on French VAT regulations for renovation work. |
| confidence_modifier | float | A base confidence score (0.0-1.0) that reflects the system's confidence in accurately pricing this task. Tasks with more variables or complexity have lower confidence scores. This is used to calculate the overall quote confidence. |

## Usage in the System

These values are loaded by the `LaborCalculator` class in `labor_calc.py` and used to calculate labor costs for each task. The system adjusts these base values based on:

1. Room size (smaller rooms have higher per-square-meter costs)
2. Location (prices vary by city)
3. Project complexity

## Example

For "Wall Painting" in a "Bathroom":
- Base labor is 1.25 hours per square meter
- Standard hourly rate is €35.00
- Profit margin is 15%
- VAT rate is 10%
- Base confidence in the estimate is 0.85 (85%)

For a 4m² bathroom in Marseille, this would result in approximately 5.5 hours of labor at a cost of €192.50 before margin and VAT.
