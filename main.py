# main.py - YouthVital dashboard (integrates all four modules)
from food_module import FoodModule
from sleep_module import SleepModule
from movement_module import MovementModule
from connection_module import ConnectionModule


def vitality_score(modules):
    """Vitality = 0.25*Food + 0.25*Sleep + 0.25*Movement + 0.25*Connection."""
    return sum(m.calculate_score() for m in modules.values()) * 0.25


def show_dashboard(modules):
    print("\n========== YOUTHVITAL DASHBOARD ==========")
    for key, m in modules.items():
        print(f"{key}. {m.module_name:<15} score: {m.calculate_score():>3}/100")
    print(f"Overall Vitality Score: {vitality_score(modules):.1f}/100")


def main():
    modules = {          # 4 instantiated objects (polymorphic: all are WellnessModule)
        "1": FoodModule(),
        "2": SleepModule(),
        "3": MovementModule(),
        "4": ConnectionModule(),
    }
    while True:
        show_dashboard(modules)
        choice = input("Open module (1-4) or 0 to exit: ").strip()
        if choice == "0":
            print("Goodbye!")
            break
        if choice in modules:
            modules[choice].display_menu()
        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()
