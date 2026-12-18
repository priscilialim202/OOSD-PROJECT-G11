
from food_module import FoodModule
from sleep_module import SleepModule
from movement_module import MovementModule
from connection_module import ConnectionModule


def vitality_score(modules):
    return sum(
        module.calculate_score()
        for module in modules.values()
    ) * 0.25


def show_welcome():
    print("\n")
    print("          Welcome to YouthVital")
    print("   Your journey to a healthier lifestyle.")
    print()


def show_dashboard(modules):
    print("\n          YOUR WELLNESS DASHBOARD")
    print("          ----------------------\n")

    for key, module in modules.items():
        print(f"  {key}. {module.module_name}")
        score = module.calculate_score()
        print(f"     Score: {score:.1f}/100")
        print()

    overall = vitality_score(modules)

    print(f"  Overall Vitality Score: {overall:.1f}/100")
    print()
    print("  1. Fuel & Nourish")
    print("  2. Rest & Reset")
    print("  3. Rise & Active")
    print("  4. Bond & Connect")
    print("  0. Exit")


def main():
    modules = {
        "1": FoodModule(),
        "2": SleepModule(),
        "3": MovementModule(),
        "4": ConnectionModule(),
    }

    show_welcome()

    while True:
        show_dashboard(modules)

        choice = input("\n  Select a module (0-4): ").strip()

        if choice == "0":
            print("\n  Thank you for using YouthVital. Take care!\n")
            break

        elif choice in modules:
            modules[choice].display_menu()
            input("\n  Press ENTER to return to dashboard...")

        else:
            print("\n  Invalid choice. Please select 0-4.")
            input("  Press ENTER to continue...")


if __name__ == "__main__":
    main()
