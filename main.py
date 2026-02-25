import csv
import matplotlib.pyplot as plt
import json
from datetime import datetime
class Transaction:
    def __init__(self, t_type, amount, category, date):
        self.type = t_type
        self.amount = amount
        self.category = category
        self.date = date   # NEW
class User:
    def __init__(self, username, password):
        self.username = username
        self.password = password
        self.transactions = []
        self.limits = {}

    def add_transaction(self, transaction):
        self.transactions.append(transaction)

    def get_summary(self):
        income = sum(t.amount for t in self.transactions if t.type == "income")
        expense = sum(t.amount for t in self.transactions if t.type == "expense")
        balance = income - expense
        return income, expense, balance

    def highest_spending_category(self):
        category_totals = {}
        for t in self.transactions:
            if t.type == "expense":
                category_totals[t.category] = category_totals.get(t.category, 0) + t.amount
        if not category_totals:
            return None, 0
        highest_category = max(category_totals, key=category_totals.get)
        return highest_category, category_totals[highest_category]

    def set_limit(self, category, amount):
        self.limits[category] = amount

    def get_category_total(self, category):
        return sum(
            t.amount for t in self.transactions
            if t.type == "expense" and t.category == category
        )
class FinanceManager:
    def __init__(self):
        self.users = {}
        self.load_data()  # Load data at program start

    def monthly_report(self, user):
        month = input("Enter month (YYYY-MM): ")

        monthly_transactions = [
            t for t in user.transactions if t.date.startswith(month)
        ]

        if not monthly_transactions:
            print("No transactions found for this month.")
            return

        income = sum(t.amount for t in monthly_transactions if t.type == "income")
        expense = sum(t.amount for t in monthly_transactions if t.type == "expense")
        balance = income - expense

        print("\n--- Monthly Report ---")
        print("Month:", month)
        print("Income:", income)
        print("Expense:", expense)
        print("Balance:", balance)
    # -------- Data Persistence --------
    def load_data(self):
        try:
            with open("data.json", "r") as file:
                data = json.load(file)
                for username, info in data.items():
                    user = User(username, info["password"])

                    # ✅ Restore limits safely
                    user.limits = info.get("limits", {})

                    for t in info["transactions"]:
                        transaction = Transaction(
                            t["type"],
                            t["amount"],
                            t["category"],
                            t["date"]
                        )
                        user.add_transaction(transaction)

                    self.users[username] = user
        except FileNotFoundError:
            self.users = {}

    def save_data(self):
        data = {}
        for username, user in self.users.items():
            data[username] = {
                "password": user.password,
                "transactions": [
                    {
                        "type": t.type,
                        "amount": t.amount,
                        "category": t.category,
                        "date": t.date
                    }
                    for t in user.transactions
                ],
                "limits": user.limits  # ✅ ADD THIS LINE
            }

        with open("data.json", "w") as file:
            json.dump(data, file)
    def export_monthly_csv(self, user):
        month = input("Enter month (YYYY-MM): ")

        monthly_transactions = [
            t for t in user.transactions if t.date.startswith(month)
        ]

        if not monthly_transactions:
            print("No transactions found for this month.")
            return

        filename = f"{month}-report.csv"

        with open(filename, mode="w", newline="") as file:
            writer = csv.writer(file)

            # Header row
            writer.writerow(["Type", "Amount", "Category", "Date"])

            # Data rows
            for t in monthly_transactions:
                writer.writerow([t.type, t.amount, t.category, t.date])

        print(f"Monthly report exported successfully as {filename}!")
    # -------- User Registration & Login --------
    def register(self):
        username = input("Enter username: ")
        password = input("Enter password: ")

        if username in self.users:
            print("User already exists!")
        else:
            self.users[username] = User(username, password)
            print("Registration successful!")
            self.save_data()

    def login(self):
        username = input("Enter username: ")
        password = input("Enter password: ")

        if username in self.users and self.users[username].password == password:
            print("Login successful!")
            return self.users[username]
        else:
            print("Invalid credentials!")
            return None

    def set_expense_limit(self, user):
        try:
            category = input("Enter category: ").strip().title()
            amount = float(input("Enter limit amount: "))
            if amount <= 0:
                print("Limit must be positive!")
                return
            user.set_limit(category, amount)
            print(f"Limit set for {category}!")
            self.save_data()
        except ValueError:
            print("Invalid amount!")

    # -------- Menu & Transaction Management --------
    def user_menu(self, user):
        while True:
            print(f"\n--- Welcome {user.username} ---")
            print("1. Add Income")
            print("2. Add Expense")
            print("3. View Summary")
            print("4. Highest Spending Category")
            print("5. Set Expense Limit")
            print("6.Monthly Report")
            print("7.Export Monthly CSV")
            print("8. Logout")
            print("9. Monthly Expense Chart")

            choice = input("Choose option: ")

            if choice == "1":
                self.add_transaction(user, "income")
            elif choice == "2":
                self.add_transaction(user, "expense")
            elif choice == "3":
                self.view_summary(user)
            elif choice == "4":
                self.show_highest_category(user)
            elif choice == "5":
                self.set_expense_limit(user)
            elif choice == "6":
                self.monthly_report(user)
            elif choice == "7":
                self.export_monthly_csv(user)
            elif choice == "8":
                print("Logging out...")
                self.save_data()
            elif choice == "9":
                self.monthly_expense_chart(user)
                break
            else:
                print("Invalid choice!")

    def add_transaction(self, user, t_type):
        try:
            amount = float(input("Enter amount: "))
            if amount <= 0:
                print("Amount must be positive!")
                return

            category = input("Enter category: ").strip().title()

            # Automatically take current date
            date = datetime.now().strftime("%Y-%m-%d")

            transaction = Transaction(t_type, amount, category, date)
            user.add_transaction(transaction)

            print(f"{t_type.capitalize()} added successfully!")

            # 🚨 Limit check
            if t_type == "expense":
                total = user.get_category_total(category)
                if category in user.limits and total > user.limits[category]:
                    print("⚠ WARNING: You exceeded the limit!")

            self.save_data()

        except ValueError:
            print("Invalid amount entered!")

    def view_summary(self, user):
        if not user.transactions:
            print("No transactions recorded yet.")
            return
        income, expense, balance = user.get_summary()
        print("\n--- Financial Summary ---")
        print("Total Income:", income)
        print("Total Expense:", expense)
        print("Balance:", balance)

    def show_highest_category(self, user):
        category, amount = user.highest_spending_category()
        if not category:
            print("No expenses recorded yet.")
            return
        print("\n--- Highest Spending Category ---")
        print("Category:", category)
        print("Amount Spent:", amount)

     # add at top of file

    def monthly_expense_chart(self, user):
        month = input("Enter month for chart (YYYY-MM): ").strip()

        # Filter expenses for that month
        monthly_expenses = [
            t for t in user.transactions
            if t.type == "expense" and t.date[:7] == month
        ]

        if not monthly_expenses:
            print("No expenses found for this month.")
            return

        # Sum expenses by category
        category_totals = {}
        for t in monthly_expenses:
            category_totals[t.category] = category_totals.get(t.category, 0) + t.amount

        # Prepare data for pie chart
        labels = list(category_totals.keys())
        sizes = list(category_totals.values())

        # Plot pie chart
        plt.figure(figsize=(6, 6))
        plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=140)
        plt.title(f"Expenses by Category - {month}")
        plt.show()
if __name__ == "__main__":
    fm = FinanceManager()

    while True:
        print("\n--- Smart Finance Manager ---")
        print("1. Register")
        print("2. Login")
        print("3. Exit")

        choice = input("Choose option: ")

        if choice == "1":
            fm.register()
        elif choice == "2":
            user = fm.login()
            if user:
                fm.user_menu(user)
        elif choice == "3":
            print("Exiting...")
            break
        else:
            print("Invalid choice!")