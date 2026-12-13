# Retail360 — Phase 1 Starter

Retail360 is a synthetic enterprise retail data engineering and analytics portfolio project.

## Phase 1 objective
Generate repeatable source-system extracts locally. No Azure subscription or paid cloud service is required.

## Requirements
- Python 3.10+
- Git (recommended)
- VS Code (recommended)

The generator uses only the Python standard library.

## Setup (Windows PowerShell)
```powershell
py --version
mkdir Retail360-Data-Platform
cd Retail360-Data-Platform
# Copy/extract this starter into this folder
py src/generate_data.py
py src/validate_data.py
py -m unittest discover -s tests -v
```

## Generate a smaller test dataset
```powershell
py src/generate_data.py --customers 100 --products 25 --orders 500 --seed 42
```

## Default dataset volumes
- 1,000 customers
- 100 products
- 10,000 orders plus one intentional duplicate order row
- 1–4 order lines per order
- One payment row per generated order
- Seven days of inventory snapshots across three warehouses
- Shipments for orders with DELIVERED or SHIPPED status

## Source layout
`data/raw/` contains the generated source extracts. `schemas/` documents the source contracts.

## Intentional data imperfections
- A small percentage of customers have blank city.
- One duplicate order row is appended to test deduplication later.
- A small percentage of inventory rows have negative available quantity to test quarantine.
- Some payments are pending, failed or refunded.
- In-transit shipments have blank delivery timestamps.

These are controlled test conditions, not accidental generator defects.

## Phase 1 acceptance criteria
1. Generator completes with no exceptions.
2. All seven source datasets are created.
3. `py src/validate_data.py` passes all checks.
4. `py -m unittest discover -s tests -v` passes.
5. Re-running with the same seed produces the same logical records (timestamps in product updated_at are time-relative, so exact file bytes can differ).

## Next phase
Import the generated files into Databricks Free Edition and create the Bronze Delta tables. We will first inspect the workspace's available file/volume options rather than assume a particular storage path.
