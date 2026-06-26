import sys
from modules.menu  import display_menu
from modules.file_manager import FileManager
from modules.data_processor import DataProcessor
from modules.report_generator import ReportGenerator
from modules.scheduler import TaskScheduler

def main():
    print("\n" + "="*50)
    print(" PYTHON TASK AUTOMATION SYSTEM ")
    print("="*50)
    print("  Automate repetitive tasks with ease\n")

    file_mgr = FileManager()
    data_proc = DataProcessor()
    report_gen = ReportGenerator()
    scheduler = TaskScheduler()

    modules = {
        "1": ("File Management", file_mgr.run),
        "2": ("Data Processing", data_proc.run),
        "3": ("Report Generation", report_gen.run),
        "4": ("Task Scheduler", scheduler.run),
        "5": ("Run Demo (All Modules)", run_demo),
        "0": ("Exit", None),
    }

    while True:
        display_menu(modules)
        choice = input("\n Enter your choice: ")
        if choice == "0":
            print("\n  Goodbye! Automation makes life easier.\n")
            sys.exit(0)
        elif choice in modules:
            name, func = modules[choice]
            print(f"\n  ── {name} ──")
            if choice == "5":
                func(file_mgr, data_proc, report_gen, scheduler)
            else:
                func()
        else:
            print(" [!] Invalid choice. Please try again.")


def run_demo(file_mgr, data_proc, report_gen, scheduler):
    """Run a full demonstration of all modules."""
    print("\n  Running full demo...\n")
    file_mgr.demo()
    data_proc.demo()
    report_gen.demo()
    scheduler.demo()
    print("\n  Demo complete! Check the 'output/' folder for results.")
 
 
if __name__ == "__main__":
    main()


