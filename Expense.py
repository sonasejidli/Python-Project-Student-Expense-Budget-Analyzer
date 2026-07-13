import uuid
from datetime import datetime


def parse_date(value):
    if not value:
        raise ValueError("Wrong date format:")

    value = value.strip()

    for fmt in ("%Y-%m-%d", "%d %B", "%d %b", "%d-%m-%Y", "%d/%m/%Y"):
        try:
            parsed = datetime.strptime(value, fmt)
            return parsed.strftime("%Y-%m-%d")
        except ValueError:
            continue

    month_map = {
        "yanvar": "01",
        "fevral": "02",
        "mart": "03",
        "aprel": "04",
        "may": "05",
        "iyun": "06",
        "iyul": "07",
        "avqust": "08",
        "sentyabr": "09",
        "oktyabr": "10",
        "noyabr": "11",
        "dekabr": "12",
    }

    parts = value.lower().split()
    if len(parts) == 2 and parts[1] in month_map:
        try:
            day = int(parts[0])
            month = month_map[parts[1]]
            return f"{datetime.now().year:04d}-{month}-{day:02d}"
        except ValueError:
            pass

    raise ValueError("Wrong date format:")


class Expense:
    def __init__(
        self,
        item=None,
        price=None,
        payment_method="card",
        note="",
        date=None,
        expense_id=None,
        title=None,
        category="Uncategorized",
        amount=None,
    ):
        if title is None:
            title = item
        if amount is None:
            amount = price

        if not title or title.strip() == "":
            raise ValueError("Empty title")

        if amount is None or amount <= 0:
            raise ValueError("Invalid amount:")

        if date is None:
            raise ValueError("Wrong date format:")

        try:
            normalized_date = parse_date(date)
        except ValueError:
            raise ValueError("Wrong date format:")

        self.id = str(expense_id) if expense_id is not None else str(uuid.uuid4())
        self.title = title
        self.category = category
        self.amount = float(amount)
        self.item = title
        self.price = self.amount
        self.payment_method = payment_method
        self.note = note
        self.date = normalized_date

    def __str__(self):
        return f"[{self.title}] ${self.amount:.2f} - {self.payment_method} - {self.note} - {self.date}"


expense_list = []
expense_list.append(Expense("Americano", 5.50, "Cash", "Morning Coffee", "2026-07-13"))
expense_list.append(Expense("Latte", 8.75, "Cash", "Afternoon break", "2026-07-13"))


def ExpenseManager(expenses, target_id):
    for task in expenses:
        if task.id == target_id:
            return task
    return None


def filter_by_payment_method(task_list):
    return [task for task in task_list if not task.completed]


if __name__ == "__main__":
    search_target = expense_list[1].id
    found = ExpenseManager(expense_list, search_target)
    print(found)
    
    



    


