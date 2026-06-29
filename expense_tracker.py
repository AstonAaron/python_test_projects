import json
import csv
from datetime import datetime
import matplotlib.pyplot as plt

expenses = []
FILE_NAME = "expenses.json"


def load_expenses():
    global expenses

    try:
        with open(FILE_NAME, "r") as file:
            expenses = json.load(file)
    except FileNotFoundError:
        expenses = []


def save_expenses():
    with open(FILE_NAME, "w") as file:
        json.dump(expenses, file, indent=4)


def add_expense():
    name = input("Expense Name: ")
    category = input("Category: ")
    amount = float(input("Amount: $"))

    date = input("Date (YYYY-MM-DD) or press Enter for today: ")

    if date == "":
        date = datetime.today().strftime("%Y-%m-%d")

    expense = {
        "id": datetime.now().timestamp(),
        "name": name,
        "category": category,
        "amount": amount,
        "date": date
    }

    expenses.append(expense)
    save_expenses()

    print("Expense added!\n")


def view_expenses():
    if not expenses:
        print("No expenses found.\n")
        return

    print("\nAll Expenses")
    print("-" * 50)

    for expense in expenses:
        print(
            f"ID: {expense['id']}\n"
            f"Name: {expense['name']}\n"
            f"Category: {expense['category']}\n"
            f"Amount: ${expense['amount']:.2f}\n"
            f"Date: {expense['date']}\n"
        )


def show_total():
    total = sum(expense["amount"] for expense in expenses)
    print(f"\nTotal Spent: ${total:.2f}\n")


def delete_expense():
    view_expenses()

    if not expenses:
        return

    try:
        expense_id = float(input("Enter the ID of the expense to delete: "))
    except ValueError:
        print("Invalid ID.\n")
        return

    for expense in expenses:
        if expense["id"] == expense_id:
            expenses.remove(expense)
            save_expenses()
            print("Expense deleted!\n")
            return

    print("Expense not found.\n")


def search_expenses():
    search_term = input("Search by name or category: ").lower()

    results = [
        expense for expense in expenses
        if search_term in expense["name"].lower()
        or search_term in expense["category"].lower()
    ]

    if not results:
        print("No matching expenses found.\n")
        return

    print("\nSearch Results")
    print("-" * 50)

    for expense in results:
        print(
            f"Name: {expense['name']}\n"
            f"Category: {expense['category']}\n"
            f"Amount: ${expense['amount']:.2f}\n"
            f"Date: {expense['date']}\n"
        )


def monthly_report():
    month = input("Enter month as YYYY-MM: ")

    matching_expenses = [
        expense for expense in expenses
        if expense["date"].startswith(month)
    ]

    if not matching_expenses:
        print("No expenses found for that month.\n")
        return

    total = sum(expense["amount"] for expense in matching_expenses)

    print(f"\nMonthly Report for {month}")
    print("-" * 50)

    for expense in matching_expenses:
        print(f"{expense['date']} | {expense['name']} | ${expense['amount']:.2f}")

    print(f"\nTotal for {month}: ${total:.2f}\n")


def export_to_csv():
    if not expenses:
        print("No expenses to export.\n")
        return

    with open("expenses.csv", "w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["id", "name", "category", "amount", "date"]
        )

        writer.writeheader()
        writer.writerows(expenses)

    print("Expenses exported to expenses.csv\n")


def show_category_chart():
    if not expenses:
        print("No expenses to chart.\n")
        return

    category_totals = {}

    for expense in expenses:
        category = expense["category"]
        amount = expense["amount"]

        if category in category_totals:
            category_totals[category] += amount
        else:
            category_totals[category] = amount

    categories = list(category_totals.keys())
    totals = list(category_totals.values())

    plt.bar(categories, totals)
    plt.title("Spending by Category")
    plt.xlabel("Category")
    plt.ylabel("Amount Spent")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()


def main():
    load_expenses()

    while True:
        print("Expense Tracker")
        print("1. Add Expense")
        print("2. View Expenses")
        print("3. Show Total")
        print("4. Delete Expense")
        print("5. Search Expenses")
        print("6. Monthly Report")
        print("7. Export to CSV")
        print("8. Show Spending Chart")
        print("9. Exit")

        choice = input("Choose an option: ")

        if choice == "1":
            add_expense()
        elif choice == "2":
            view_expenses()
        elif choice == "3":
            show_total()
        elif choice == "4":
            delete_expense()
        elif choice == "5":
            search_expenses()
        elif choice == "6":
            monthly_report()
        elif choice == "7":
            export_to_csv()
        elif choice == "8":
            show_category_chart()
        elif choice == "9":
            print("Goodbye!")
            break
        else:
            print("Invalid option.\n")


main()