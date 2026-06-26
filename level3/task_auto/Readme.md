# Python Task Automation System

A modular, zero-dependency automation toolkit built with Python's standard library.

## Features

| Module | Capabilities |
|---|---|
| **File Manager** | Organise files by type, bulk rename, find duplicates, archive old files |
| **Data Processor** | Clean CSVs, merge datasets, filter rows, summary statistics, CSV→JSON |
| **Report Generator** | Auto-generate styled HTML, plain-text, and CSV reports from any data |
| **Task Scheduler** | Register, persist, and run recurring background tasks with logging |

## Quick Start

```bash
# Run interactively
python main.py

# Run the full demo (no prompts)
# Choose option [5] from the menu, or edit main.py to call run_demo() directly
```

## Project Structure

```
task_automation/
├── main.py                   # Entry point & main menu
├── requirements.txt
├── modules/
│   ├── __init__.py
│   ├── menu.py               # Menu display helpers
│   ├── file_manager.py       # File management automation
│   ├── data_processor.py     # Data processing automation
│   ├── report_generator.py   # Report generation automation
│   └── scheduler.py          # Task scheduling & logging
└── output/                   # All generated files land here
    ├── file_management/
    ├── data_processing/
    ├── reports/
    ├── task_registry.json
    └── automation.log
```

## Requirements

- Python 3.10+
- No third-party packages required

## Example Usage

```python
from modules.file_manager import FileManager
from modules.data_processor import DataProcessor
from modules.report_generator import ReportGenerator

# Organise a messy downloads folder
fm = FileManager()
fm.organize_by_type("/home/user/Downloads")

# Clean a CSV and get stats
dp = DataProcessor()
data = dp.load_csv("sales.csv")
cleaned, removed = dp.clean_data(data)
print(dp.summary_statistics(cleaned, "revenue"))

# Generate an HTML report
rg = ReportGenerator()
rg.generate_html_report(cleaned, title="Sales Report Q1")
```