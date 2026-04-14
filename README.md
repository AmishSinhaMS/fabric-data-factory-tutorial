# 🚕 Data Factory End-to-End Tutorial — Microsoft Fabric
### NYC Taxi Green Data | Bronze → Gold Medallion Architecture

---

## 📋 Overview

This repository contains a complete, working implementation of the [Microsoft Fabric Data Factory end-to-end tutorial](https://learn.microsoft.com/en-us/fabric/data-factory/tutorial-end-to-end-introduction) — optimized for speed on trial capacity.

**What's different from the official tutorial:**
- **Module 1:** Uses a PySpark notebook instead of Copy Data Assistant (~30s vs 30+ minutes)
- **Module 2:** Uses a PySpark notebook instead of Dataflow Gen2 (automatable via API)
- **Module 3:** Orchestration pipeline chains both notebooks (same as tutorial)

### Architecture

```
NYC Taxi Green Sample Data (5,000 rows, Jan 2015)
    │
    ▼  Module 1: "01 - Ingest Bronze Data" notebook
┌──────────────────────────────────┐
│  nyc_taxi_lakehouse              │
│  Tables/Bronze                   │  Raw taxi trip records
│  (5,000 rows)                    │  All columns preserved
└──────────┬───────────────────────┘
           │
           ▼  Module 2: "02 - Transform to Gold" notebook
┌──────────────────────────────────┐
│  Tables/Gold                     │  Filtered + enriched data
│  • storeAndFwdFlag = 'Y' only   │  Merged with vendor discounts
│  • Jan 1–31, 2015               │  TotalAfterDiscount calculated
└──────────────────────────────────┘
           │
           ▼  Module 3: "NYC Taxi Pipeline"
┌──────────────────────────────────┐
│  Pipeline                        │  Notebook 01 → Notebook 02
│  (schedulable daily)             │  On-success chaining
└──────────────────────────────────┘
```

---

## 🚀 Quick Start (Deploy to Fabric in 5 Minutes)

### Prerequisites
- Microsoft Fabric trial or paid capacity
- A Fabric workspace

### Step 1: Create a Lakehouse
1. Open your Fabric workspace
2. **+ New item** → **Lakehouse** → Name: `nyc_taxi_lakehouse`

### Step 2: Generate and Upload Sample Data
Run this Python script locally to generate the NYC Taxi sample CSV:

```bash
python data/generate_sample_data.py
```

Then upload `nyc_taxi_green_jan2015.csv` to your lakehouse:
1. Open `nyc_taxi_lakehouse`
2. Click **Files** → **Upload** → select the CSV file

### Step 3: Import Notebooks
1. In your workspace, click **Import** → **Notebook** → **From this computer**
2. Upload both notebooks from the `notebooks/` folder
3. For each notebook, **attach** the `nyc_taxi_lakehouse` as the default lakehouse

### Step 4: Run the Notebooks
1. Open `01 - Ingest Bronze Data` → **Run All** (~30 seconds)
2. Open `02 - Transform to Gold` → **Run All** (~45 seconds)

### Step 5: Create the Pipeline (Module 3)
1. **+ New item** → **Pipeline** → Name: `NYC Taxi Pipeline`
2. Add **Notebook** activity → select `01 - Ingest Bronze Data`
3. Add another **Notebook** activity → select `02 - Transform to Gold`
4. Connect them: drag the green ✓ from step 1 to step 2
5. **Save** → **Run**

---

## 📁 Repository Structure

```
fabric-data-factory-tutorial/
├── README.md                          # This file
├── notebooks/
│   ├── 01_Ingest_Bronze_Data.ipynb    # Module 1: Raw data → Bronze table
│   └── 02_Transform_to_Gold.ipynb     # Module 2: Bronze → Gold (filtered + discounts)
├── pipelines/
│   └── NYC_Taxi_Pipeline.json         # Module 3: Orchestration pipeline definition
├── data/
│   └── generate_sample_data.py        # Script to generate NYC Taxi sample CSV
├── .gitignore
└── LICENSE
```

---

## 📓 Module Details

### Module 1: Ingest Bronze Data

**Notebook:** `01_Ingest_Bronze_Data.ipynb`

| Step | What Happens |
|------|-------------|
| 1 | Enable V-Order and Optimize Write for performance |
| 2 | Read NYC Taxi Green CSV from lakehouse `Files/` |
| 3 | Write as `Bronze` delta table |

**Output:** `Tables/Bronze` — 5,000 raw taxi trip records

### Module 2: Transform to Gold

**Notebook:** `02_Transform_to_Gold.ipynb`

| Step | What Happens |
|------|-------------|
| 1 | Read `Bronze` delta table |
| 2 | Convert pickup datetime to date, filter `storeAndFwdFlag = 'Y'` |
| 3 | Filter to January 1–31, 2015 date range |
| 4 | Download vendor discounts CSV from [GitHub](https://raw.githubusercontent.com/ekote/azure-architect/master/Generated-NYC-Taxi-Green-Discounts.csv) |
| 5 | Unpivot discounts (columns → rows), divide by 100 |
| 6 | Left join trips with discounts on VendorID + Date |
| 7 | Calculate `TotalAfterDiscount = totalAmount × (1 - Discount)` |
| 8 | Write as `Gold` delta table |

**Output:** `Tables/Gold` — Enriched trips with discount-adjusted totals

### Module 3: Orchestration Pipeline

**Pipeline:** `NYC_Taxi_Pipeline.json`

```
┌─────────────────────┐     On Success     ┌─────────────────────┐
│ Ingest Bronze Data  │ ──────────────────▶ │ Transform to Gold   │
│ (Notebook 01)       │                     │ (Notebook 02)       │
└─────────────────────┘                     └─────────────────────┘
```

- Chained with on-success dependency
- Each step has retry=1 with 60s interval
- Schedulable (e.g., daily at 8 PM)

---

## 📊 Data Dictionary

### Bronze Table
| Column | Type | Description |
|--------|------|-------------|
| vendorID | int | Taxi vendor (1 or 2) |
| lpepPickupDatetime | timestamp | Pickup date/time |
| lpepDropoffDatetime | timestamp | Dropoff date/time |
| passengerCount | int | Number of passengers |
| tripDistance | float | Trip distance in miles |
| fareAmount | float | Base fare |
| tipAmount | float | Tip amount |
| tollsAmount | float | Toll charges |
| totalAmount | float | Total fare charged |
| storeAndFwdFlag | string | Y/N — whether trip was store-and-forward |
| paymentType | int | Payment method (1=Credit, 2=Cash, etc.) |

### Gold Table (additional columns)
| Column | Type | Description |
|--------|------|-------------|
| pickupDate | date | Extracted pickup date |
| Discount | float | Vendor discount rate (0.0–0.20) |
| TotalAfterDiscount | float | `totalAmount × (1 - Discount)` |

### Discounts CSV
| Column | Description |
|--------|-------------|
| VendorID | Taxi vendor (1 or 2) |
| Date columns | One column per day (Jan 1–31, 2015), values are discount % (0–20) |

---

## ⚡ Performance Notes

| Approach | Duration | Data Volume |
|----------|----------|-------------|
| **Tutorial (Copy Job)** | 30+ minutes | Full NYC Taxi dataset (~millions of rows) |
| **This repo (PySpark)** | ~2 minutes | 5,000 rows (Jan 2015 sample) |

The sample is sufficient for learning the tutorial concepts. To use the full dataset, modify the notebook to use Fabric's built-in NYC Taxi sample data connector in the Copy Data Assistant.

---

## 🔗 References

- [Official Tutorial: Data Factory end-to-end](https://learn.microsoft.com/en-us/fabric/data-factory/tutorial-end-to-end-introduction)
- [Module 1: Create a pipeline](https://learn.microsoft.com/en-us/fabric/data-factory/tutorial-end-to-end-pipeline)
- [Module 2: Transform with dataflow](https://learn.microsoft.com/en-us/fabric/data-factory/tutorial-end-to-end-dataflow)
- [Module 3: Automate and schedule](https://learn.microsoft.com/en-us/fabric/data-factory/tutorial-end-to-end-integration)
- [Discounts CSV source](https://raw.githubusercontent.com/ekote/azure-architect/master/Generated-NYC-Taxi-Green-Discounts.csv)

---

> 📝 **Last updated:** April 2026 | **Dataset:** NYC Taxi Green (January 2015 sample)
