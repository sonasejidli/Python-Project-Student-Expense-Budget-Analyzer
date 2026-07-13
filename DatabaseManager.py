import sqlite3
from Expense import Expense


class DatabaseManager:
    def __init__(self, db_name="expenses.db"):
        self.db_name = db_name
        self.connection = None
        try:
            self._connect()
            self._create_table()
        except sqlite3.Error as e:
            raise ConnectionError(f"Database connection error: {e}")

    def _connect(self):
        self.connection = sqlite3.connect(self.db_name)

    def _create_table(self):
        cursor = self.connection.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='expenses'")
        table_exists = cursor.fetchone() is not None

        if not table_exists:
            cursor.execute(
                """
                CREATE TABLE expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    category TEXT NOT NULL,
                    amount REAL NOT NULL,
                    date TEXT NOT NULL,
                    payment_method TEXT,
                    note TEXT
                )
                """
            )
            self.connection.commit()
            return

        cursor.execute("PRAGMA table_info(expenses)")
        columns = [row[1] for row in cursor.fetchall()]

        required_columns = {"title", "category", "amount", "date"}
        if required_columns.issubset(set(columns)):
            return

        cursor.execute("ALTER TABLE expenses RENAME TO expenses_legacy")
        cursor.execute(
            """
            CREATE TABLE expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                date TEXT NOT NULL,
                payment_method TEXT,
                note TEXT
            )
            """
        )

        if "description" in columns:
            cursor.execute(
                """
                INSERT INTO expenses (title, category, amount, date, payment_method, note)
                SELECT COALESCE(description, 'Untitled'), category, amount, date, 'card', ''
                FROM expenses_legacy
                """
            )
        elif "Item" in columns:
            cursor.execute(
                """
                INSERT INTO expenses (title, category, amount, date, payment_method, note)
                SELECT COALESCE(Item, 'Untitled'), category, amount, date, 'card', ''
                FROM expenses_legacy
                """
            )
        else:
            cursor.execute(
                """
                INSERT INTO expenses (title, category, amount, date, payment_method, note)
                SELECT 'Untitled', 'Uncategorized', amount, date, 'card', ''
                FROM expenses_legacy
                """
            )

        cursor.execute("DROP TABLE expenses_legacy")
        self.connection.commit()

    def save_expense(self, expense_or_title, amount=None, category=None, date=None, payment_method="card", note=""):
        if isinstance(expense_or_title, Expense):
            expense = expense_or_title
            title = expense.title
            category = expense.category
            amount = expense.amount
            date = expense.date
            payment_method = expense.payment_method
            note = expense.note
        else:
            title = expense_or_title
            if amount is None:
                raise ValueError("Amount is required")
            if category is None:
                category = "Uncategorized"
            if date is None:
                raise ValueError("Date is required")

        try:
            cursor = self.connection.cursor()
            cursor.execute(
                """INSERT INTO expenses (title, category, amount, date, payment_method, note)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (title, category, amount, date, payment_method, note),
            )
            self.connection.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            raise ConnectionError(f"Database connection error: {e}")

    def load_all_expenses(self):
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM expenses")
        return cursor.fetchall()

    def update_expense(self, expense_id, title, category, amount, date, payment_method, note):
        cursor = self.connection.cursor()
        cursor.execute(
            """
            UPDATE expenses
            SET title = ?, category = ?, amount = ?, date = ?, payment_method = ?, note = ?
            WHERE id = ?
            """,
            (title, category, amount, date, payment_method, note, expense_id),
        )
        self.connection.commit()

        if cursor.rowcount == 0:
            raise ValueError(f"ID {expense_id} No expense was found")

    def delete_expense(self, expense_id):
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        self.connection.commit()
        if cursor.rowcount == 0:
            raise ValueError(f"ID {expense_id} No expense was found")

    def search_expenses(self, keyword=None, category=None, min_amount=None, max_amount=None):
        query = "SELECT * FROM expenses WHERE 1=1"
        params = []

        if keyword:
            query += " AND (title LIKE ? OR note LIKE ?)"
            params.extend([f"%{keyword}%", f"%{keyword}%"])

        if category:
            query += " AND category = ?"
            params.append(category)

        if min_amount is not None:
            query += " AND amount >= ?"
            params.append(min_amount)

        if max_amount is not None:
            query += " AND amount <= ?"
            params.append(max_amount)

        cursor = self.connection.cursor()
        cursor.execute(query, params)
        return cursor.fetchall()

    def close(self):
        if self.connection:
            self.connection.close()

