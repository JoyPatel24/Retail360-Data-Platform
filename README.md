# Retail360 - Enterprise Retail Data Engineering & Analytics Platform

Retail360 is a synthetic enterprise retail data engineering and analytics portfolio project.

## Phase 1: Source Data Generation

### Objective
Generate repeatable source-system extracts locally. No Azure subscription or paid cloud service is required.

### Requirements
- Python 3.10+
- Git
- VS Code

The generator uses only the Python standard library.

### Setup (Windows PowerShell)

```powershell
py --version
py src/generate_data.py
py src/validate_data.py
py -m unittest discover -s tests -v
```

### Generate a smaller test dataset

```powershell
py src/generate_data.py --customers 100 --products 25 --orders 500 --seed 42
```

### Default dataset volumes
- 1,000 customers
- 100 products
- 10,000 orders plus one intentional duplicate order row
- 1–4 order lines per order
- One payment row per generated order
- Seven days of inventory snapshots across three warehouses
- Shipments for orders with DELIVERED or SHIPPED status

### Source layout

`data/raw/` contains the generated source extracts. `schemas/` documents the source contracts.

### Intentional data imperfections
- A small percentage of customers have blank city.
- One duplicate order row is appended to test deduplication later.
- A small percentage of inventory rows have negative available quantity to test quarantine.
- Some payments are pending, failed or refunded.
- In-transit shipments have blank delivery timestamps.

These are controlled test conditions, not accidental generator defects.

### Phase 1 acceptance criteria
1. Generator completes with no exceptions.
2. All seven source datasets are created.
3. `py src/validate_data.py` passes all checks.
4. `py -m unittest discover -s tests -v` passes.
5. Re-running with the same seed produces the same logical records (timestamps in product updated_at are time-relative, so exact file bytes can differ).

### Next phase

Import the generated files into Databricks Free Edition and create the Bronze Delta tables. We will first inspect the workspace's available file/volume options rather than assume a particular storage path.
---

## Phase 2: Databricks Data Engineering

### Objective
Build an end-to-end retail data pipeline using Databricks Free Edition and the Medallion Architecture.

### Environment
- Databricks Free Edition
- Unity Catalog
- Unity Catalog Volumes
- Apache Spark / PySpark
- Delta tables

### Bronze Layer
Notebook: `databricks/bronze/01_Bronze_Ingestion.ipynb`

- Ingests seven raw retail datasets.
- Uses Unity Catalog Volume storage.
- Creates Bronze tables for downstream processing.

### Silver Layer
Notebook: `databricks/silver/02_Silver_Transformation.ipynb`

- Cleans and standardizes records.
- Removes duplicate orders.
- Validates data quality.
- Rejects invalid inventory records.

### Silver Validation Results

| Dataset | Valid Records |
|---|---:|
| Customers | 1,000 |
| Products | 100 |
| Orders | 10,000 |
| Order Items | 24,846 |
| Payments | 10,000 |
| Shipments | 6,603 |
| Inventory | 2,098 |

Two invalid inventory records were rejected.

### Gold Layer
Notebook: `databricks/gold/03_gold_analytics.ipynb`

Creates business-ready analytical tables:

- `dim_customers`
- `dim_products`
- `fact_sales`
- `fact_payments`
- `fact_shipments`
- `fact_inventory`

Gold sales validation:
- Sales records: 24,846
- Distinct order items: 24,846
- Missing order references: 0
- Missing product references: 0
- Missing customer references: 0

## Phase 3: Power BI Analytics

### Objective
Build an interactive retail analytics report using the Gold layer.

### Technology
- Microsoft Power BI Desktop
- Power BI Project (PBIP)
- DAX
- Power Query
- Semantic modelling

### Deliverables
The `powerbi/` directory contains:
- PBIP project file.
- Report definition.
- Semantic model definition.
- Model relationships and DAX measures.

## End-to-End Execution Order

1. Generate source datasets using Phase 1.
2. Validate the generated datasets.
3. Execute Bronze ingestion.
4. Execute Silver transformation and quality validation.
5. Execute Gold analytical transformations.
6. Connect Power BI to the Gold datasets.
7. Refresh the semantic model and explore the report.

## Environment Notes

The current Bronze pipeline uses the Unity Catalog Volume path:

`/Volumes/retail360_catalog/bronze/raw_files/raw/`

Reproducing the pipeline in another workspace requires the corresponding catalog, schemas, volume, and raw input files.

## Repository and Version Control

Git tracks the source notebooks, project documentation, and Power BI project files.

Generated datasets, credentials, local cache files, and PBIX binaries should remain excluded from version control.
