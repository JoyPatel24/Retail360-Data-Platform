# Retail360 — Enterprise Retail Data Engineering & Analytics Platform

Retail360 is an end-to-end retail data engineering and business intelligence portfolio project. It demonstrates how raw retail data can be generated, ingested, cleaned, transformed into analytical datasets, and presented through an interactive Power BI report.

The project uses **Databricks Free Edition** and **Power BI Desktop**, with no paid cloud subscription required for the development workflow.

## Project Highlights

- Synthetic retail source-data generation using Python.
- Medallion architecture implemented with Databricks and Delta tables.
- Bronze ingestion, Silver cleansing, and Gold analytics.
- Data-quality checks, deduplication, and invalid-record handling.
- Power BI semantic model with relationships and DAX measures.
- Six-page interactive Power BI report.
- Version-controlled Power BI Project (PBIP).

## Architecture

```text
Python Source Data Generation
            |
            v
       Raw CSV Files
            |
            v
   Databricks Bronze Layer
            |
            v
   Databricks Silver Layer
   Cleaning and Validation
            |
            v
    Databricks Gold Layer
   Business-ready Analytics
            |
            v
      Power BI Desktop
   Semantic Model and DAX
            |
            v
    Six-page Retail360 Report
```

## Technology Stack

| Area | Technologies |
|---|---|
| Data generation | Python |
| Data engineering | Databricks Free Edition, PySpark |
| Storage and processing | Unity Catalog, Delta tables, Unity Catalog Volumes |
| Data architecture | Medallion Architecture |
| Analytics | Power BI Desktop, Power Query, DAX |
| Project format | Power BI Project (PBIP) |
| Version control | Git and GitHub |

## Data Engineering

### Phase 1 — Source Data Generation

The Python generator creates repeatable synthetic retail source datasets.

**Default source volumes**

| Dataset | Generated records |
|---|---:|
| Customers | 1,000 |
| Products | 100 |
| Inventory | 2,100 |
| Orders | 10,001, including one intentional duplicate |
| Order items | 24,846 |
| Payments | 10,000 |
| Shipments | 6,603 |

The source data includes controlled imperfections to test downstream data-quality handling, including blank customer cities, a duplicate order, invalid inventory quantities, and incomplete delivery timestamps.

Run the generator and validation scripts:

```powershell
py --version
py src/generate_data.py
py src/validate_data.py
py -m unittest discover -s tests -v
```

Generate a smaller test dataset:

```powershell
py src/generate_data.py --customers 100 --products 25 --orders 500 --seed 42
```

### Phase 2 — Databricks Data Engineering

The pipeline uses the Medallion Architecture.

**Bronze — Ingestion**

Notebook: `databricks/bronze/01_Bronze_Ingestion.ipynb`

- Ingests seven source datasets.
- Reads files from a Unity Catalog Volume.
- Creates Bronze Delta tables.
- Initial source validation passed for all seven datasets.

**Silver — Transformation and Data Quality**

Notebook: `databricks/silver/02_Silver_Transformation.ipynb`

- Standardizes and cleans source records.
- Removes the intentional duplicate order.
- Applies data-quality checks.
- Rejects invalid inventory records.

Verified Silver record counts:

| Dataset | Valid records |
|---|---:|
| Customers | 1,000 |
| Products | 100 |
| Orders | 10,000 |
| Order items | 24,846 |
| Payments | 10,000 |
| Shipments | 6,603 |
| Inventory | 2,098 |
| **Total** | **54,647** |

Two invalid inventory records were rejected, leaving 54,647 valid records from 54,649 processed records.

**Gold — Business-ready Analytics**

Notebook: `databricks/gold/03_gold_analytics.ipynb`

The Gold layer contains the following analytical tables:

- `dim_customers`
- `dim_products`
- `fact_sales`
- `fact_payments`
- `fact_shipments`
- `fact_inventory`

Verified sales data checks:

| Check | Result |
|---|---:|
| Sales records | 24,846 |
| Distinct order items | 24,846 |
| Missing order references | 0 |
| Missing product references | 0 |
| Missing customer references | 0 |

Verified sales aggregates:

| Metric | Value |
|---|---:|
| Gross sales | 624,012,209.07 |
| Discount amount | 37,626,956.42 |
| Net sales | 586,385,252.65 |
| Total cost | 400,685,172.06 |
| Gross profit | 185,700,080.59 |

These values reflect the generated synthetic dataset and are not real business results.

## Power BI Analytics

The Power BI solution uses the Gold datasets to provide an interactive view of retail operations.

**Project location:** `powerbi/Retail360_MCP_Backup.pbip`

The PBIP project includes the report definition and semantic model definition. The semantic model contains relationships and DAX measures.

### Dashboard Screenshots

The report contains six pages:

#### 1. Executive Overview

![Executive Overview](images/1.%20Executive%20Overview.png)

#### 2. Sales Analytics

![Sales Analytics](images/2.%20Sales%20Analytics.png)

#### 3. Customer Analytics

![Customer Analytics](images/3.%20Customer%20Analytics.png)

#### 4. Product & Inventory

![Product and Inventory](images/4.%20Product%20%26%20Inventory.png)

#### 5. Payment Analytics

![Payment Analytics](images/5.%20Payment%20Analytics.png)

#### 6. Shipment Operations

![Shipment Operations](images/6.%20Shipment%20Operations.png)

## Repository Structure

```text
Retail360-Phase1-Starter/
├── data/                 # Generated source data
├── databricks/
│   ├── bronze/           # Bronze ingestion notebook
│   ├── silver/           # Silver transformation notebook
│   └── gold/             # Gold analytics notebook
├── images/               # Power BI dashboard screenshots
├── powerbi/
│   ├── Retail360_MCP_Backup.pbip
│   ├── Retail360_MCP_Backup.Report/
│   └── Retail360_MCP_Backup.SemanticModel/
├── schemas/              # Source data contracts
├── src/                  # Python data generation and validation
├── tests/                # Automated Python tests
├── requirements.txt
└── README.md
```

## Reproducing the Project

### 1. Generate and validate source data

Install Python 3.10 or later, then run:

```powershell
py src/generate_data.py
py src/validate_data.py
py -m unittest discover -s tests -v
```

### 2. Prepare Databricks

Use Databricks Free Edition and configure the required Unity Catalog catalog, schemas, and volume.

The original Bronze ingestion workflow uses:

```text
/Volumes/retail360_catalog/bronze/raw_files/raw/
```

Upload the generated source files to the corresponding volume location before running the ingestion notebook.

### 3. Run the Databricks pipeline

Execute the notebooks in order:

1. `databricks/bronze/01_Bronze_Ingestion.ipynb`
2. `databricks/silver/02_Silver_Transformation.ipynb`
3. `databricks/gold/03_gold_analytics.ipynb`

### 4. Open the Power BI project

Open `powerbi/Retail360_MCP_Backup.pbip` using Power BI Desktop.

Configure the appropriate Databricks connection and credentials for your own workspace if you are rebuilding the model from scratch. The original workspace catalog and volume paths may need adjustment.

## Data Quality and Design Considerations

- Duplicate orders are intentionally introduced and removed during Silver processing.
- Invalid inventory quantities are rejected rather than passed into analytical outputs.
- Referential checks are applied to Gold sales data.
- Synthetic data is used so the project can be demonstrated without exposing real customer or commercial information.
- Reproducing the pipeline in another workspace requires the corresponding Unity Catalog objects and source files.

## Version Control

The repository tracks source code, notebooks, documentation, dashboard screenshots, and the PBIP report and semantic model definitions.

Power BI binary backups (`.pbix` and `.pbit`), local cache files, credentials, and temporary files should remain outside Git.

## Project Status

The source-data generation, Databricks Bronze/Silver/Gold pipeline, and six-page Power BI report have been developed and verified in the project workspace.

---

**Retail360 — From raw retail data to business-ready insights.**
