import json
import time
import threading
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Callable

logger = logging.getLogger(__name__)
logging.basicConfig(
    filename = "output/automation.log",
    level= logging.INFO,
    format = "%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

class Task:

    def __init__(
            self,
            name: str,
            func: Callable | None,
            interval_seconds: int = 60,      # FIX: was `str = int` (wrong type/default)
            description: str = "",
    ):
        self.name = name                      # FIX: removed trailing comma (was a tuple)
        self.func = func                      # FIX: removed trailing comma (was a tuple)
        self.interval_seconds = interval_seconds
        self.description = description        # FIX: was `self.description` (self-reference)
        self.last_run: datetime | None = None
        self.run_count: int = 0
        self.enabled: bool = True
        self.errors: int = 0

    def is_due(self) -> bool:
        if not self.enabled:
            return False
        if self.last_run is None:
            return True
        return (datetime.now() - self.last_run).total_seconds() >= self.interval_seconds
    
    def run(self):
        if self.func is None:
            return 
        try:
            self.func()
            self.last_run = datetime.now()
            self.run_count += 1
            msg = f"Task '{self.name}' completed (run #{self.run_count})"
            logger.info(msg)
            return True, msg
        except Exception as exc:
            self.errors += 1
            msg = f"Task '{self.name}' FAILED: {exc}"
            logger.error(msg)
            return False, msg
        
    def to_dict(self) -> dict:
        return{
            "name": self.name,
            "description": self.description,
            "interval_seconds": self.interval_seconds,
            "last_run": self.last_run.isoformat() if self.last_run else None,
            "run_count": self.run_count,
            "enabled": self.enabled,
            "errors": self.errors,

        }

class TaskScheduler:

    registry_file = Path("output/task_registry.json")

    def __init__(self):
        self.tasks: dict[str, Task] = {}
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None
        Path("output").mkdir(exist_ok=True)

    # ── Interactive menu ──                  FIX: all methods were nested inside __init__

    def run(self):
        self._register_built_in_tasks()
        options = {
            "1": ("List all tasks", self._show_tasks),
            "2": ("Run a task now", self._run_task_now),
            "3": ("Enable / disable a task", self._toggle_task),
            "4": ("Start background scheduler (5 sec)", self._start_bg),
            "5": ("Show task log", self._show_log),
            "0": ("Back", None),
        }
        while True:
            print("\n Task Scheduler Options:")
            for k, (label, _) in options.items():
                print(f"[{k}] {label}")
            choice = input("\n Choice: ").strip()
            if choice == "0":
                self.stop()                   # FIX: was self.stoop() (typo)
                break
            elif choice in options:
                _, func = options[choice]
                if func:
                    func()

    def _show_tasks(self):
        if not self.tasks:
            print("No tasks registered.")
            return
        print(f"\n {'Name':<25} {'Interval':>10} {'Runs':>6} {'Errors':>7} {'Enabled':>8}")
        print("  " + "-" * 60)
        for t in self.tasks.values():         # FIX: was self.tasks.valuess() (typo)
            ivl = f"{t.interval_seconds}s"
            print(f"  {t.name:<25} {ivl:>10} {t.run_count:>6} {t.errors:>7} {'✓' if t.enabled else '✗':>8}")

    def _run_task_now(self):
        name = input("Task name: ")
        if name not in self.tasks:
            print("[!] Task not found.")
            return 
        ok, msg = self.tasks[name].run()
        self.save_registry()
        print(f" {'✓' if ok else '✗'} {msg}")
    
    def _toggle_task(self):                   # FIX: was _toogle_task (typo), menu referenced _toggle_task
        name = input("Task Name: ")
        if name not in self.tasks:
            print("[!] Task not found.")
            return 
        t = self.tasks[name]
        t.enabled = not t.enabled
        state = "enabled" if t.enabled else "disabled"
        print(f"Task '{name}' is now {state}.")
        self.save_registry()

    def _start_bg(self):
        print("Starting scheduler for 5 seconds — tasks will run if due...")
        self.start(check_interval=1)
        time.sleep(5)
        self.stop()                           # FIX: was self.stop("Scheduler stopped.") — stop() takes no args
        print("Scheduler stopped.")
        self.save_registry()
    
    def _show_log(self):
        log_file = Path("output/automation.log")
        if not log_file.exists():
            print("No log file yet.")
            return 
        lines = log_file.read_text().splitlines()[-20:]
        print("\n  Last 20 log entries:")
        for line in lines:
            print(f" {line}")

    # ── Core automation methods ────────

    def register(self, task: Task):
        self.tasks[task.name] = task

    def start(self, check_interval: int = 60):
        self._stop_event.clear()
        self._thread = threading.Thread(
            target = self._run_loop, args=(check_interval,), daemon=True
        )
        self._thread.start()

    def stop(self):
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=5)
    
    def run_due_tasks(self):
        results = []
        for task in self.tasks.values():
            if task.is_due():
                result = task.run()
                results.append(result)
        return results
    
    def save_registry(self):
        data = {name: task.to_dict() for name, task in self.tasks.items()}
        self.registry_file.write_text(json.dumps(data, indent=2))

    def load_registry(self):
        if not self.registry_file.exists():
            return
        content = self.registry_file.read_text().strip()
        if not content:          # FIX: guard against empty file → JSONDecodeError
            return
        data = json.loads(content)
        for name, meta in data.items():
            if name in self.tasks:
                t = self.tasks[name]
                t.run_count = meta.get("run_count", 0)   # FIX: was "run_Count" (wrong casing)
                t.errors = meta.get("errors", 0)
                t.enabled = meta.get("enabled", True)
                lr = meta.get("last_run")
                t.last_run = datetime.fromisoformat(lr) if lr else None

    # ── Demo ─────

    def demo(self):
        self._register_built_in_tasks()
        print(f"Registered tasks: {list(self.tasks.keys())}")

        results = []
        for task in self.tasks.values():
            task.last_run = None
            ok, msg = task.run()
            results.append(ok)
        self.save_registry()
        print(f"Executed: {sum(results)}/{len(results)} tasks successful")
        print(f"Registry saved to: {self.registry_file}")
    
    # ── Built-in sample tasks ────────

    def _register_built_in_tasks(self):
        self.register(Task(
            name="daily-backup",
            func=self._task_backup,
            interval_seconds=86400,
            description="Backs up output folder daily",
        ))
        self.register(Task(
            name="log_rotation",
            func=self._task_rotate_logs,
            interval_seconds=3600,
            description="Rotates logs every hour",
        ))
        self.register(Task(
            name="health_check",
            func=self._task_health_check,
            interval_seconds=300,
            description="Writes a health-check heartbeat",
        ))
        self.register(Task(
            name="temp_cleanup",
            func=self._task_cleanup_temp,
            interval_seconds=43200,
            description="Removes temp files every 12 hours",
        ))
        self.load_registry()

    # ── Sample task implementations ──

    def _task_backup(self):
        stamp = datetime.now().strftime("%Y%m%d")
        marker = Path("output") / f"backup_marker_{stamp}.txt"
        marker.write_text(f"Backup run at {datetime.now()}")

    def _task_rotate_logs(self):
        log = Path("output/automation.log")
        if log.exists() and log.stat().st_size > 1_000_000:  # 1 MB
            archive = log.with_suffix(f".{datetime.now():%Y%m%d%H%M%S}.log")
            log.rename(archive)
        
    def _task_health_check(self):
        hb = Path("output/heartbeat.json")
        hb.write_text(json.dumps({"status": "ok", "at": datetime.now().isoformat()}))

    def _task_cleanup_temp(self):
        tmp = Path("output/tmp")
        if tmp.exists():
            for f in tmp.glob("*"):
                f.unlink(missing_ok=True)

    # ── Internal run loop ─────

    def _run_loop(self, interval: int):
        while not self._stop_event.is_set():
            self.run_due_tasks()
            self._stop_event.wait(interval)
