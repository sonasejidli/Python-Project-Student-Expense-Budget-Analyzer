import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


class ReportGenerator:
    def __init__(self, expenses):
        self.expenses = expenses

    def _to_dataframe(self):
        if not self.expenses:
            return pd.DataFrame(columns=["id", "title", "category", "amount", "date", "payment_method", "note"])

        rows = []
        for exp in self.expenses:
            rows.append(
                {
                    "id": getattr(exp, "id", None),
                    "title": getattr(exp, "title", getattr(exp, "item", "")),
                    "category": getattr(exp, "category", "Uncategorized"),
                    "amount": float(getattr(exp, "amount", getattr(exp, "price", 0.0))),
                    "date": getattr(exp, "date", ""),
                    "payment_method": getattr(exp, "payment_method", ""),
                    "note": getattr(exp, "note", ""),
                }
            )
        df = pd.DataFrame(rows)
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        return df

    def total_spent(self):
        return float(self._to_dataframe()["amount"].sum())

    def average_spending(self):
        return float(self._to_dataframe()["amount"].mean()) if not self._to_dataframe().empty else 0.0

    def highest_expense(self):
        df = self._to_dataframe()
        if df.empty:
            return None
        row = df.loc[df["amount"].idxmax()]
        return row.to_dict()

    def lowest_expense(self):
        df = self._to_dataframe()
        if df.empty:
            return None
        row = df.loc[df["amount"].idxmin()]
        return row.to_dict()

    def spending_by_category(self):
        df = self._to_dataframe()
        if df.empty:
            return {}
        return df.groupby("category")["amount"].sum().to_dict()

    def spending_by_payment_method(self):
        df = self._to_dataframe()
        if df.empty:
            return {}
        return df.groupby("payment_method")["amount"].sum().to_dict()

    def monthly_spending_summary(self):
        df = self._to_dataframe()
        if df.empty:
            return {}
        df = df.dropna(subset=["date"])
        if df.empty:
            return {}
        monthly = df.set_index("date").resample("ME")["amount"].sum().to_dict()
        return {k.strftime("%Y-%m"): float(v) for k, v in monthly.items()}

    def export_to_csv(self, filepath):
        try:
            df = self._to_dataframe()
            df.to_csv(filepath, index=False)
        except IOError as e:
            raise IOError(f"CSV export xətası: {e}")

    def save_category_spending_chart(self, filepath=None):
        output_path = Path(filepath or "reports/category_spending.png")
        output_path.parent.mkdir(parents=True, exist_ok=True)

        category_totals = self.spending_by_category()
        if not category_totals:
            fig, ax = plt.subplots()
            ax.text(0.5, 0.5, "No expense data", ha="center", va="center")
            ax.set_axis_off()
            fig.tight_layout()
            fig.savefig(output_path, dpi=150)
            plt.close(fig)
            return str(output_path)

        labels = list(category_totals.keys())
        values = list(category_totals.values())

        fig, ax = plt.subplots(figsize=(8, 5))
        ax.bar(labels, values, color="#4C78A8")
        ax.set_title("Spending by Category")
        ax.set_ylabel("Amount (AZN)")
        ax.set_xlabel("Category")
        ax.tick_params(axis="x", rotation=30)
        fig.tight_layout()
        fig.savefig(output_path, dpi=150)
        plt.close(fig)
        return str(output_path)

    def save_monthly_spending_chart(self, filepath=None):
        output_path = Path(filepath or "reports/monthly_spending.png")
        output_path.parent.mkdir(parents=True, exist_ok=True)

        monthly_totals = self.monthly_spending_summary()
        if not monthly_totals:
            fig, ax = plt.subplots()
            ax.text(0.5, 0.5, "No monthly data", ha="center", va="center")
            ax.set_axis_off()
            fig.tight_layout()
            fig.savefig(output_path, dpi=150)
            plt.close(fig)
            return str(output_path)

        months = list(monthly_totals.keys())
        values = list(monthly_totals.values())

        fig, ax = plt.subplots(figsize=(8, 5))
        ax.plot(months, values, marker="o", linewidth=2, color="#F58518")
        ax.set_title("Monthly Spending Trend")
        ax.set_ylabel("Amount (AZN)")
        ax.set_xlabel("Month")
        ax.tick_params(axis="x", rotation=30)
        fig.tight_layout()
        fig.savefig(output_path, dpi=150)
        plt.close(fig)
        return str(output_path)

    def save_report_as_txt(self, filepath):
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(f"Total spent: {self.total_spent():.2f} AZN\n")
                f.write(f"Average spending: {self.average_spending():.2f} AZN\n")
                f.write(f"Highest expense: {self.highest_expense()}\n")
                f.write(f"Lowest expense: {self.lowest_expense()}\n")
                f.write("Spending by category:\n")
                for category, amount in self.spending_by_category().items():
                    f.write(f"  {category}: {amount:.2f} AZN\n")
                f.write("Spending by payment method:\n")
                for method, amount in self.spending_by_payment_method().items():
                    f.write(f"  {method}: {amount:.2f} AZN\n")
                f.write("Monthly summary:\n")
                for month, amount in self.monthly_spending_summary().items():
                    f.write(f"  {month}: {amount:.2f} AZN\n")
        except IOError as e:
            raise IOError(f"report error: {e}")