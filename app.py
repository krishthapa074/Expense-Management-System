from flask import Flask, render_template, request, redirect, url_for
import os

app = Flask(_name_)

EXPENSE_FILE = "expenses.txt"
BUDGET_FILE = "budget.txt"

# ---------- Helper Functions ----------
def read_expenses():
    expenses = []
    if os.path.exists(EXPENSE_FILE):
        with open(EXPENSE_FILE, "r") as f:
            for line in f:
                parts = line.strip().split(",")
                if len(parts) == 3:
                    amount, category, desc = parts
                    expenses.append({"amount": float(amount), "category": category, "desc": desc})
    return expenses

def write_expense(amount, category, desc):
    with open(EXPENSE_FILE, "a") as f:
        f.write(f"{amount},{category},{desc}\n")

def get_total_expense():
    expenses = read_expenses()
    return sum(e["amount"] for e in expenses)

def get_budget():
    if os.path.exists(BUDGET_FILE):
        with open(BUDGET_FILE, "r") as f:
            return float(f.read().strip())
    return 0.0

def set_budget(amount):
    with open(BUDGET_FILE, "w") as f:
        f.write(str(amount))

# ---------- Routes ----------
@app.route("/")
def index():
    expenses = read_expenses()
    total = get_total_expense()
    budget = get_budget()
    warning = ""
    warning_class = ""

    if budget > 0:
        percent = (total / budget) * 100
        if percent < 70:
            warning = f"✅ You are within your budget. ({percent:.0f}% used)"
            warning_class = "green"
        elif percent < 100:
            warning = f"⚠ You are close to exceeding your budget! ({percent:.0f}% used)"
            warning_class = "yellow"
        else:
            warning = f"🚨 You have exceeded your monthly budget by ₹{total - budget:.2f}!"
            warning_class = "red"

    return render_template("index.html", expenses=expenses, total=total, budget=budget, warning=warning, warning_class=warning_class)


@app.route("/add", methods=["GET", "POST"])
def add_expense():
    if request.method == "POST":
        amount = float(request.form["amount"])
        category = request.form["category"]
        desc = request.form["desc"]
        write_expense(amount, category, desc)
        return redirect(url_for("index"))
    return render_template("add_expense.html")

@app.route("/set_budget", methods=["GET", "POST"])
def set_budget_page():
    if request.method == "POST":
        budget = float(request.form["budget"])
        set_budget(budget)
        return redirect(url_for("index"))
    current_budget = get_budget()
    return render_template("set_budget.html", current_budget=current_budget)
@app.route("/reset")
def reset():
    # Clear the expenses file
    open(EXPENSE_FILE, "w").close()
    return redirect(url_for("index"))


if _name_ == "_main_":
    app.run(debug=True)