from DatabaseManager import DatabaseManager
from ExpenseManager import ExpenseManager
from Expense import Expense
from DatabaseManager import DatabaseManager
from ExpenseManager import ExpenseManager
from ReportGenerator import ReportGenerator

def main():
    try:
        db = DatabaseManager()
        manager = ExpenseManager()
    except ConnectionError as e:
        print(f"Error: {e}")
        return

    while True:
        print("\n1. Add new expense")
        print("2. Show all expenses")
        print("3. Exit")
        print("4. Update expense")
        print("5. Search expense")
        print("6. Generate reports")

        choice = input("Choose an option (1-6 or 'exit'): ").strip().lower()
        if choice in {"exit", "quit", "q"}:
            db.close()
            break
        if choice not in {"1", "2", "3", "4", "5", "6"}:
            print("Invalid menu choice. Please enter 1, 2, 3, 4, 5, 6, or 'exit'.")
            continue

        try:
            if choice == "1":
                item = input("Item name: ").strip()
                amount = float(input("Price: ").strip())
                payment = input("Payment method: ").strip()
                note = input("Note: ").strip()
                date = input("Date (YYYY-MM-DD): ").strip()

                expense = Expense(item=item, price=amount, payment_method=payment, note=note, date=date)
                db.save_expense(expense)
                manager.add_expense(item, amount, f"{payment} - {note} ({date})")
                print("The expense was successfully added.")

            elif choice == "2":
                expenses = manager.get_all_expenses()
                if not expenses:
                    print("No expenses yet.")
                else:
                    for exp in manager.iter_expenses():
                        print(exp)

            elif choice == "4":
                expense_id = int(input("ID of the expense to be updated: ").strip())
                title = input("New title: ").strip()
                category = input("New category: ").strip()
                amount = float(input("New amount: ").strip())
                date = input("New Date (YYYY-MM-DD): ").strip()
                payment_method = input("New payment method: ").strip()
                note = input("New note: ").strip()
                manager.update_expense(expense_id, title, category, amount, date, payment_method, note)
                print("The expense has been updated!")

            elif choice == "5":
                keyword = input("Search term (can be left blank): ").strip() or None
                category = input("Category (can be left blank): ").strip() or None
                results = manager.search(keyword=keyword, category=category)
                if not results:
                    print("No results found.")
                else:
                    for exp in results:
                        print(exp)

            elif choice == "6":
                expenses = manager.get_all_expenses()
                report = ReportGenerator(expenses)
                print("\n=== Expense Reports ===")
                print(f"Total spending: {report.total_spent():.2f} AZN")
                print(f"Average spending: {report.average_spending():.2f} AZN")
                highest = report.highest_expense()
                lowest = report.lowest_expense()
                print("Highest expense:", highest)
                print("Lowest expense:", lowest)
                print("Spending by category:", report.spending_by_category())
                print("Spending by payment method:", report.spending_by_payment_method())
                print("Monthly spending summary:", report.monthly_spending_summary())

                category_path = report.save_category_spending_chart()
                monthly_path = report.save_monthly_spending_chart()
                print(f"Saved category chart: {category_path}")
                print(f"Saved monthly chart: {monthly_path}")

            else:
                db.close()
                break

        except ValueError as e:
            print(f"Error: {e}")
        except FileNotFoundError as e:
            print(f"Error: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()
