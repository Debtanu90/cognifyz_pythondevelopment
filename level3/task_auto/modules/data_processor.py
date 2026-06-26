import csv
import json
import os
import statistics
from pathlib import Path
from collections import defaultdict
from datetime import datetime

class DataProcessor:
    def __init__(self, base_dir: str = "output/data_processing"):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def run(self):
        options = {
            "1": ("Clean a CSV file", self._interactive_clean),
            "2": ("Merge CSV files", self._interactive_merge),
            "3": ("Filter rows", self._interactive_filter),
            "4": ("Summary statistics", self._interactive_stats),
            "5": ("Convert CSV → JSON", self._interactive_convert),
            "0": ("Back", None),
        }
        while True:
            print("\nData Processing Options:")
            for k, (label, _) in options.items():
                print(f"    [{k}] {label}")
            choice = input("\n  Choice: ").strip()
            if choice == "0":
                break
            elif choice in options:
                _, func = options[choice]
                func()

    def _interactive_clean(self):
        path = input("CSV file path:")
        data = self.load_csv(path)
        if data is None:
            return
        cleaned, removed = self.clean_data(data)
        out = self._save_csv(cleaned, "cleaned.csv")
        print(f"  ✓ Removed {removed} rows. Saved to {out}")

    def _interactive_merge(self):
        paths = input("  Enter CSV file paths (comma-separated): ").strip().split(",")
        datasets = [self.load_csv(p.strip()) for p in paths]
        datasets = [d for d in datasets if d is not None]
        if len(datasets) < 2:
            print("  [!] Need at least 2 valid files.")
            return
        merged = self.merge_datasets(datasets)
        out = self._save_csv(merged, "merged.csv")
        print(f"  ✓ Merged {len(datasets)} files → {len(merged)} rows. Saved: {out}")

    def _interactive_filter(self):
        path = input("  CSV file path: ").strip()
        data = self.load_csv(path)
        if data is None:
            return
        if data:
            print(f"  Columns: {list(data[0].keys())}")
        col = input("  Filter by column: ").strip()
        val = input("  Keep rows where value equals: ").strip()
        filtered = self.filter_rows(data, col, val)
        out = self._save_csv(filtered, "filtered.csv")
        print(f"  ✓ {len(filtered)} rows matched. Saved: {out}")

    def _interactive_stats(self):
        path = input("  CSV file path: ").strip()
        data = self.load_csv(path)
        if data is None:
            return
        col = input("  Column to analyse (numeric): ").strip()
        stats = self.summary_statistics(data, col)
        if stats:
            print(f"\n  Statistics for '{col}':")
            for k, v in stats.items():
                print(f"    {k:<12}: {v}")

    def _interactive_convert(self):
        path = input("  CSV file path: ").strip()
        data = self.load_csv(path)
        if data is None:
            return
        out = self.base_dir / "output.json"
        with open(out, "w") as f:
            json.dump(data, f, indent=2)
        print(f"  ✓ Converted to JSON: {out}")

# ── Core automation methods

    def load_csv(self, filepath: str) -> list[dict] | None:
        if not os.path.isfile(filepath):
            print(f"  [!] File not found: {filepath}")
            return None
        with open(filepath, newline="", encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))
        
    def clean_data(self, data: list[dict]) -> tuple[list[dict], int]:
        cleaned = []
        removed = 0
        for row in data:
            stripped = {k.strip(): v.strip() for k, v in row.items()}
            if all(stripped.values()):      # drop rows with any empty field
                cleaned.append(stripped)
            else:
                removed += 1
        return cleaned, removed
    
    def merge_datasets(self, datasets: list[list[dict]]) -> list[dict]:
        """Merge multiple CSV datasets (must share headers)."""
        merged = []
        for ds in datasets:
            merged.extend(ds)
        return merged
    
    def filter_rows(self, data: list[dict], column: str, value: str) -> list[dict]:
        """Keep only rows where column == value (case-insensitive)."""
        return [row for row in data if row.get(column, "").lower() == value.lower()]
    
    def transform_column(
        self, data: list[dict], column: str, func
    ) -> list[dict]:
        
        for row in data:
            if column in row:
                row[column] = func(row[column])
        return data

    def summary_statistics(self, data: list[dict], column: str) -> dict | None:
        try:
            values = [float(row[column]) for row in data if row.get(column)]
        except (ValueError, KeyError):
            print(f"  [!] Column '{column}' is not numeric or doesn't exist.")
            return None
        if not values:
            return None
        return {
            "count":    len(values),
            "min":      round(min(values), 4),
            "max":      round(max(values), 4),
            "mean":     round(statistics.mean(values), 4),
            "median":   round(statistics.median(values), 4),
            "stdev":    round(statistics.stdev(values), 4) if len(values) > 1 else 0,
        }
    
    def group_and_aggregate(
        self, data: list[dict], group_col: str, agg_col: str
    ) -> dict:
        groups = defaultdict(float)
        for row in data:
            try:
                groups[row[group_col]] += float(row.get(agg_col, 0))
            except (ValueError, KeyError):
                pass
        return dict(groups)
    
# ── Demo

    def demo(self):
        sample = self.base_dir / "sample_sales.csv"
        rows = [
            ["date", "product", "region", "quantity", "revenue"],
            ["2024-01-01", "Widget A", "North", "10", "500"],
            ["2024-01-02", "Widget B", "South", "5", ""],      # missing revenue
            ["2024-01-03", "Widget A", "North", "8", "400"],
            ["2024-01-04", "Widget C", "East", "12", "600"],
            ["2024-01-05", "Widget B", "South", "7", "350"],
            ["2024-01-06", "", "West", "3", "150"],       
        ]
        with open(sample, "w", newline="") as f:
            csv.writer(f).writerows(rows)

        data = self.load_csv(str(sample))
        cleaned, removed = self.clean_data(data)
        print(f"    Rows loaded: {len(data)}, removed (dirty): {removed}, kept: {len(cleaned)}")
    
        stats = self.summary_statistics(cleaned, "revenue")
        if stats:
            print(f"    Revenue — mean: {stats['mean']}, median: {stats['median']}")
    
        grouped = self.group_and_aggregate(cleaned, "region", "revenue")
        print(f"    Revenue by region: {grouped}")
    
        self._save_csv(cleaned, "sales_cleaned.csv")

# ── Helpers
    def _save_csv(self, data: list[dict], filename: str) -> str:
        if not data:
            return "(empty)"
        out = self.base_dir / filename
        with open(out, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
        return str(out)
        