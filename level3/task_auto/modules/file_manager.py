import os
import shutil
import hashlib
import zipfile
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict

extension_map =  {
    "Images":     [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp"],
    "Videos":     [".mp4", ".avi", ".mov", ".mkv", ".flv", ".wmv"],
    "Documents":  [".pdf", ".doc", ".docx", ".txt", ".odt", ".rtf"],
    "Spreadsheets": [".xls", ".xlsx", ".csv", ".ods"],
    "Audio":      [".mp3", ".wav", ".aac", ".flac", ".ogg"],
    "Archives":   [".zip", ".tar", ".gz", ".rar", ".7z"],
    "Code":       [".py", ".js", ".html", ".css", ".java", ".cpp", ".ts"],
    "Data":       [".json", ".xml", ".yaml", ".yml", ".sql"],
}

class FileManager:
    def __init__(self, base_dir: str = "output/file_management"):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True,exist_ok=True)

# ── Interactive menu
    def run(self):
        options ={
            "1": ("Organize files by type", self._interactive_organize),
            "2": ("Bulk rename files", self._interactive_rename),
            "3": ("Find duplicate files", self._interactive_duplicates),
            "4": ("Archive old files", self._interactive_archive),
            "0": ("Back", None),
        }
        while True:
            print("\nFile Management Options:")
            for k, (label, _) in options.items():
                print(f"[{k}] {label}")
            choice = input("\nChoice:")
            if choice == "0":
                break
            elif choice in options:
                _, func = options[choice]
                func()

    def _interactive_organize(self):
        folder = input("  Enter folder path to organize: ").strip()
        if not os.path.isdir(folder):
            print(f"  [!] '{folder}' is not a valid directory.")
            return
        moved = self.organize_by_type(folder)
        print(f"  ✓ Organized {moved} files.")
 
    def _interactive_rename(self):
        folder = input("  Enter folder path: ").strip()
        prefix = input("  Enter prefix for renamed files: ").strip()
        if not os.path.isdir(folder):
            print("[!] Invalid directory.")
            return
        count = self.bulk_rename(folder, prefix)
        print(f"  ✓ Renamed {count} files.")
 
    def _interactive_duplicates(self):
        folder = input("  Enter folder path to scan: ").strip()
        if not os.path.isdir(folder):
            print("  [!] Invalid directory.")
            return
        dupes = self.find_duplicates(folder)
        if not dupes:
            print(" ✓ No duplicates found.")
        else:
            print(f"\n  Found {len(dupes)} duplicate group(s):")
            for digest, paths in dupes.items():
                print(f"    Hash {digest[:8]}...: {len(paths)} copies")
                for p in paths:
                    print(f"      • {p}")
 
    def _interactive_archive(self):
        folder = input("  Enter folder path: ").strip()
        days = int(input("  Archive files older than (days): ").strip())
        if not os.path.isdir(folder):
            print("  [!] Invalid directory.")
            return
        archive_path = self.archive_old_files(folder, days_old=days)
        print(f"✓ Archive saved to: {archive_path}")
 
# ── Core automation methods 
 
    def organize_by_type(self, folder: str) -> int:
        
        folder = Path(folder)
        moved = 0
        ext_to_category = {
            ext: cat for cat, exts in extension_map.items() for ext in exts
        }
        for file in folder.iterdir():
            if file.is_file():
                category = ext_to_category.get(file.suffix.lower(), "Others")
                dest = folder / category
                dest.mkdir(exist_ok=True)
                shutil.move(str(file), dest / file.name)
                moved += 1
        return moved
    
    def bulk_rename(self, folder: str, prefix: str, start: int = 1) -> int:
        
        folder = Path(folder)
        files = sorted(f for f in folder.iterdir() if f.is_file())
        for i, file in enumerate(files, start=start):
            new_name = f"{prefix}_{i:04d}{file.suffix}"
            file.rename(folder / new_name)
        return len(files)
 
    def find_duplicates(self, folder: str) -> dict:
        
        hash_map = defaultdict(list)
        for root, _, files in os.walk(folder):
            for fname in files:
                fpath = os.path.join(root, fname)
                digest = self._md5(fpath)
                hash_map[digest].append(fpath)
        return {k: v for k, v in hash_map.items() if len(v) > 1}
 
    def archive_old_files(self, folder: str, days_old: int = 30) -> str:
        
        folder = Path(folder)
        cutoff = datetime.now() - timedelta(days=days_old)
        archive_name = self.base_dir / f"archive_{datetime.now():%Y%m%d_%H%M%S}.zip"
        archived = 0
        with zipfile.ZipFile(archive_name, "w", zipfile.ZIP_DEFLATED) as zf:
            for file in folder.rglob("*"):
                if file.is_file():
                    mtime = datetime.fromtimestamp(file.stat().st_mtime)
                    if mtime < cutoff:
                        zf.write(file, file.relative_to(folder))
                        archived += 1
        if archived == 0:
            archive_name.unlink()
            return "(no files matched)"
        return str(archive_name)
 
    def get_folder_summary(self, folder: str) -> dict:
        
        summary = defaultdict(lambda: {"count": 0, "size_kb": 0})
        ext_to_category = {
            ext: cat for cat, exts in extension_map.items() for ext in exts
        }
        for root, _, files in os.walk(folder):
            for fname in files:
                fpath = os.path.join(root, fname)
                ext = Path(fname).suffix.lower()
                cat = ext_to_category.get(ext, "Others")
                summary[cat]["count"] += 1
                summary[cat]["size_kb"] += round(os.path.getsize(fpath) / 1024, 2)
        return dict(summary)

# ── Demo

    def demo(self):
        demo_dir = self.base_dir / "demo_folder"
        demo_dir.mkdir(exist_ok=True)
        samples = [
                ("report_2024.pdf", b"PDF content"),
                ("photo1.jpg", b"JPEG data"),
                ("photo2.jpg", b"JPEG data"),          
                ("data.csv", b"col1,col2\n1,2\n"),
                ("script.py", b"print('hello')"),
                ("notes.txt", b"Some notes here"),
            ]
        for name, content in samples:
            (demo_dir / name).write_bytes(content)

        dupes = self.find_duplicates(str(demo_dir))
        print(f"    Duplicate groups found: {len(dupes)}")
    
        # Organize
        moved = self.organize_by_type(str(demo_dir))
        print(f"    Files organized into sub-folders: {moved}")
    
        summary = self.get_folder_summary(str(demo_dir))
        for cat, info in summary.items():
            print(f"    {cat}: {info['count']} file(s), {info['size_kb']} KB")

# ── Helpers

    @staticmethod
    def _md5(filepath: str) -> str:
        h = hashlib.md5()
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        return h.hexdigest()

