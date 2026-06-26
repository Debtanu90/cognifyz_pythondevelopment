#Menu Utilities
def display_menu(modules: dict):
    print("\n" + "-"*50)
    print("Main Menu")
    for key, (name, _) in modules.items():
        icon = get_icon(key)

        try:
            print(f" [{key}] {icon} {name}")
        except UnicodeEncodeError:           # FIX: Windows cp1252 console can't render emoji
            print(f" [{key}] {name}")

    print("-"*50)

def get_icon(key):
    icons = {
        "1": "📁",
        "2": "📊",
        "3": "📝",
        "4": "⏰",
        "5": "🚀",
        "0": "🚪",
    }
    return icons.get(key, ".")