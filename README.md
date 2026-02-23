# E-Appeal Converter

Streamlit web application for converting and processing e-appeal data from multiple sources.

## Features

- **4 Processing Tabs**: Person, E-Claim, KTP, TTM
- **Data Cleaning**: Automatic whitespace trimming, decimal removal, string conversion
- **File Support**: XLS, XLSX, CSV files
- **Data Joining**: Merge datasets by transaction ID and patient ID
- **Excel Export**: Download processed results in Excel format

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
streamlit run app.py
```

## Usage

### Tab 1: Person
- Upload person data file containing columns: `cid`, `hn`, `ptname`
- Data is stored in session state for lookup in other tabs

### Tab 2: E-Claim
- Upload Appeal file (contains `tran_id`)
- Upload Hospital file (contains `tran_id`, `cid`, `vstdate`)
- Click "Process E-Claim" to join datasets and lookup person data
- Download result as Excel file

### Tab 3: KTP
- Upload Appeal file (contains `tran_id`)
- Upload Hospital file (contains `tran_id`, `cid`, `vstdate`)
- Click "Process KTP" to join datasets and lookup person data
- Download result as Excel file

### Tab 4: TTM
- Upload Appeal file (contains `tran_id`)
- Upload two Hospital files (contain `tran_id`, `vstdate`)
- Hospital files are automatically merged before joining
- Click "Process TTM" to process data
- Download result as Excel file

## Data Processing

All uploaded data undergoes automatic cleaning:
- Whitespace trimming from all columns
- Removal of trailing `.0` from numeric values
- Conversion of all columns to string format

## Output Format

Processed results are exported with columns in this order:
- `tran_id`
- `cid` 
- `hn`
- `vstdate`
- `ptname`
