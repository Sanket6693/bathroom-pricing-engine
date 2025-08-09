# Smart Bathroom Renovation Pricing Engine

A modular Python system that transforms messy voice transcripts into structured, professional renovation quotes for bathroom renovations.

## Overview

This Smart Pricing Engine takes unstructured voice transcripts describing bathroom renovation requirements and converts them into detailed, structured quotes with accurate pricing. The system uses modular components to handle different aspects of pricing calculation:

- Material costs based on quality level and location
- Labor calculations based on task complexity and room size
- VAT rules specific to renovation tasks
- Margin protection and confidence scoring

## Project Structure

```
/bathroom-pricing-engine/
├── pricing_engine.py         # Main engine that orchestrates the pricing process
├── pricing_logic/
│   ├── material_db.py        # Material cost database and calculations
│   ├── labor_calc.py         # Labor time and cost calculations
│   └── vat_rules.py          # VAT rate determination and calculations
├── data/
│   ├── materials.json        # Material cost database
│   └── price_templates.csv   # Labor templates for different tasks
├── output/
│   └── sample_quote.json     # Example output quote
├── tests/
│   └── test_logic.py         # Test script for the pricing engine
└── README.md                 # This file
```

## How to Run the Code

1. Ensure you have Python 3.6+ installed
2. Clone this repository
3. Navigate to the project directory

To generate a quote from a transcript:

```python
from pricing_engine import PricingEngine

# Initialize the engine
engine = PricingEngine()

# Sample transcript
transcript = "Client wants to renovate a small 4m² bathroom. They'll remove the old tiles, redo the plumbing for the shower, replace the toilet, install a vanity, repaint the walls, and lay new ceramic floor tiles. Budget-conscious. Located in Marseille."

# Generate quote
quote = engine.generate_quote(transcript)

# Save quote to file
engine.save_quote(quote, "output/my_quote.json")

print(f"Total price: €{quote['quote_summary']['total_price_incl_vat']:.2f}")
```

To run the tests:

```bash
python tests/test_logic.py
```

## Output JSON Schema

The pricing engine generates a structured JSON quote with the following schema:

```json
{
  "project_info": {
    "client_location": "City name",
    "room_size": "Size in m²",
    "budget_type": "budget/standard/premium"
  },
  "quote_summary": {
    "total_price_excl_vat": 0.00,
    "total_vat": 0.00,
    "total_price_incl_vat": 0.00,
    "estimated_duration_days": 0,
    "global_confidence_score": 0.00
  },
  "zones": [
    {
      "zone_name": "Bathroom",
      "tasks": [
        {
          "task_name": "Task name",
          "materials": [
            {
              "name": "Material name",
              "quantity": 0,
              "unit_price": 0.00,
              "total_price": 0.00
            }
          ],
          "labor": {
            "hours": 0,
            "rate_per_hour": 0.00,
            "total_labor_cost": 0.00
          },
          "estimated_duration_hours": 0,
          "vat_rate": 0.00,
          "subtotal_excl_vat": 0.00,
          "vat_amount": 0.00,
          "subtotal_incl_vat": 0.00,
          "margin_percentage": 0.00,
          "confidence_score": 0.00
        }
      ]
    }
  ],
  "metadata": {
    "quote_generated_at": "ISO timestamp",
    "quote_valid_until": "ISO timestamp",
    "quote_version": "1.0",
    "pricing_engine_version": "1.0.0"
  }
}
```

## Pricing and Margin Logic

The pricing engine uses the following logic to calculate costs:

1. **Material Costs**: Based on material type, quality level, and quantity needed
   - Adjusted by location multipliers (e.g., Paris costs more than Marseille)
   - Three quality tiers: budget, standard, and premium

2. **Labor Costs**: Based on task complexity, room size, and location
   - Base labor hours adjusted by room size and complexity
   - Hourly rates adjusted by location
   - Different rates for different types of tasks

3. **VAT Calculation**: Based on French VAT rules
   - 10% reduced rate for renovation labor
   - 20% standard rate for materials
   - Special rates for certain tasks or regions

4. **Margin Protection**: Each task has a configurable margin percentage
   - Typically 15-20% depending on task complexity
   - Applied after material and labor costs but before VAT

5. **Confidence Scoring**: Each quote includes confidence scores
   - Task-specific confidence based on input clarity
   - Global confidence score as weighted average
   - Adjusted based on feedback memory

## Assumptions and Edge Cases

- **Room Size**: If not specified, assumes a default size of 5m²
- **Budget Level**: Defaults to "standard" if not explicitly mentioned
- **Location**: Defaults to "Marseille" if not specified
- **Task Detection**: Uses pattern matching to identify tasks; falls back to basic renovation if no tasks detected
- **Edge Cases**:
  - Very small rooms (<3m²) have higher labor costs per m²
  - Very large rooms (>12m²) have economies of scale
  - Unusual combinations of tasks may have lower confidence scores
  - Budget constraints may trigger warnings if estimated costs exceed typical budget ranges

## System Evolution

### Feedback Loops

The system includes a feedback memory mechanism that:
- Stores accepted and rejected quotes
- Adjusts pricing and confidence based on historical performance
- Learns from client feedback to improve future quotes

Implementation:
```python
engine.update_feedback_memory(quote, accepted=True, feedback={"task_adjustments": {"Wall Painting": 0.05}})
```

### Vector Memory Integration

To evolve this system with vector memory:

1. **Vectorization**: Convert quotes and transcripts to embeddings using models like sentence-transformers
2. **Storage**: Use vector databases like pgvector, Chroma, or Pinecone
3. **Similarity Search**: Find similar past projects to inform new quotes
4. **Continuous Learning**: Update embeddings as new quotes are generated and feedback received

Example implementation with Chroma:
```python
import chromadb
from sentence_transformers import SentenceTransformer

# Initialize vector DB and model
chroma_client = chromadb.Client()
collection = chroma_client.create_collection("renovation_quotes")
model = SentenceTransformer('all-MiniLM-L6-v2')

# Store quote in vector DB
def store_quote_vector(quote, transcript):
    quote_text = json.dumps(quote)
    embedding = model.encode(transcript)
    collection.add(
        ids=[quote["metadata"]["quote_generated_at"]],
        embeddings=[embedding.tolist()],
        metadatas=[{"price": quote["quote_summary"]["total_price_incl_vat"]}],
        documents=[quote_text]
    )

# Find similar quotes
def find_similar_quotes(transcript, n=3):
    query_embedding = model.encode(transcript)
    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=n
    )
    return results
```

### Real-time Supplier Updates

To improve trust in pricing:

1. **Supplier API Integration**: Connect to local supplier inventory and pricing APIs
2. **Real-time Material Costs**: Update material costs based on current market prices
3. **Availability Checks**: Verify material availability before quoting
4. **Alternative Suggestions**: Recommend alternatives when preferred materials are unavailable

Example implementation:
```python
class SupplierAPI:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://supplier-api.example.com/v1/"
    
    def check_price(self, material_id):
        endpoint = f"{self.base_url}materials/{material_id}/price"
        response = requests.get(endpoint, headers={"Authorization": f"Bearer {self.api_key}"})
        return response.json()
    
    def check_availability(self, material_id, quantity):
        endpoint = f"{self.base_url}materials/{material_id}/availability"
        response = requests.get(
            endpoint, 
            params={"quantity": quantity},
            headers={"Authorization": f"Bearer {self.api_key}"}
        )
        return response.json()
```

### Confidence Flagging

The system includes confidence scoring to flag suspicious inputs or edge cases:

- **Global Confidence Score**: Weighted average of task confidences
- **Task-specific Confidence**: Based on input clarity and pricing reliability
- **Warning Thresholds**: Quotes with confidence below 0.7 trigger warnings
- **Explanation**: Low confidence scores include explanations of uncertainty factors

## License

MIT License
