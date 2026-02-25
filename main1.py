import json
users = {}
def load_data():
    global users
    try:
        with open("data.json", "r") as file:
            users = json.load(file)
    except FileNotFoundError:
        users = {}
def save_data():
    with open("data.json", "w") as file:
        json.dump(users, file)
load_data()
def register():
    username = input("Enter username: ")
    password = input("Enter password: ")

    if username in users:
        print("User already exists!")
    else:
        users[username] = {
            "password": password,
            "transactions": []
        }
        print("Registration successful!")
    save_data()
def login():
    username = input("Enter username: ")
    password = input("Enter password: ")

    if username in users and users[username]["password"] == password:
        print("Login successful!")
        return username
    else:
        print("Invalid credentials!")
        return None
def user_menu(username):
    load_data()
    while True:
        print(f"\n--- Welcome {username} ---")
        print("1. Add Income")
        print("2. Add Expense")
        print("3. View Summary")
        print("4. Highest Spending Category")
        print("5. Logout")

        choice = input("Choose option: ")

        if choice == "1":
            add_transaction(username, "income")
        elif choice == "2":
            add_transaction(username, "expense")
        elif choice == "3":
            view_summary(username)
        elif choice == "4":
            highest_spending_category(username)
        elif choice == "5":
            print("Logging out...")
            save_data()
            break
        else:
            print("Invalid choice!")
def add_transaction(username, t_type):
    try:
        amount = float(input("Enter amount: "))
        if amount <= 0:
            print("Amount must be positive!")
            return

        category = input("Enter category: ")

        transaction = {
            "type": t_type,
            "amount": amount,
            "category": category
        }

        users[username]["transactions"].append(transaction)
        print(f"{t_type.capitalize()} added successfully!")

    except ValueError:
        print("Invalid amount entered!")
    save_data()
def view_summary(username):
    income = 0
    expense = 0

    for t in users[username]["transactions"]:
        if t["type"] == "income":
            income += t["amount"]
        else:
            expense += t["amount"]

    balance = income - expense

    print("\n--- Financial Summary ---")
    print("Total Income:", income)
    print("Total Expense:", expense)
    print("Balance:", balance)
def highest_spending_category(username):
    category_totals = {}

    for t in users[username]["transactions"]:
        if t["type"] == "expense":
            category = t["category"]
            category_totals[category] = category_totals.get(category, 0) + t["amount"]

    if not category_totals:
        print("No expenses recorded yet.")
        return

    highest_category = max(category_totals, key=category_totals.get)

    print("\n--- Highest Spending Category ---")
    print("Category:", highest_category)
    print("Amount Spent:", category_totals[highest_category])
while True:
    print("\n--- Smart Finance Manager ---")
    print("1. Register")
    print("2. Login")
    print("3. Exit")

    choice = input("Choose option: ")

    if choice == "1":
        register()
    elif choice == "2":
        user = login()
        if user:
            user_menu(user)
    elif choice == "3":
        print("Exiting...")
        break
    else:
        print("Invalid choice!")