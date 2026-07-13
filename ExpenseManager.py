import datetime
from Expense import Expense


def expense_generator(expenses):
    for expense in expenses:
        yield expense


class ExpenseManager:
    def __init__(self, db_manager=None):
        self.db = db_manager
        self.expenses = []

    def add_expense(self, category, amount, description):
        expense = {
            "id": len(self.expenses) + 1,
            "date": datetime.date.today().strftime("%Y-%m-%d"),
            "category": category,
            "amount": float(amount),
            "description": description,
        }
        self.expenses.append(expense)
        print(f"Added: ${amount} for {description}")
        return expense

    def update_expense(self, expense_id, title, category, amount, date, payment_method, note):
        if self.db is not None:
            self.db.update_expense(expense_id, title, category, amount, date, payment_method, note)
        else:
            raise ValueError("Database manager is not set")

    def delete_expense(self, expense_id):
        if self.db is not None:
            self.db.delete_expense(expense_id)
        else:
            for exp in self.expenses:
                if exp["id"] == expense_id:
                    self.expenses.remove(exp)
                    print(f"Expense ID {expense_id} deleted.")
                    return
            print("Expense ID not found.")

    def search(self, keyword=None, category=None, min_amount=None, max_amount=None):
        if self.db is not None:
            rows = self.db.search_expenses(keyword, category, min_amount, max_amount)
            return [self._row_to_expense(row) for row in rows]

        results = [
            exp for exp in self.expenses
            if (keyword is None or keyword.lower() in exp["description"].lower())
            and (category is None or exp["category"].lower() == category.lower())
        ]
        return results

    def get_all_expenses(self):
        if self.db is not None:
            rows = self.db.load_all_expenses()
            return [self._row_to_expense(row) for row in rows]
        return self.expenses

    def iter_expenses(self):
        return expense_generator(self.get_all_expenses())

    def search_expense(self, keyword):
        return self.search(keyword=keyword)

    def filter_by_category(self, category_name):
        results = [
            exp for exp in self.expenses
            if exp["category"].lower() == category_name.lower()
        ]
        return results

    def _row_to_expense(self, row):
        return Expense(
            expense_id=row[0],
            title=row[1],
            category=row[2],
            amount=row[3],
            date=row[4],
            payment_method=row[5],
            note=row[6],
        )




   
        
    
    