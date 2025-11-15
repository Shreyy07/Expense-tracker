# app.py
import mysql.connector
from mysql.connector import Error
from db_config import DB_CONFIG
from datetime import datetime
from decimal import Decimal

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)

def init_db():
    """Ensures table exists (safe to run repeatedly)."""
    sql = """
    CREATE TABLE IF NOT EXISTS expenses (
      id INT AUTO_INCREMENT PRIMARY KEY,
      amount DECIMAL(10,2) NOT NULL,
      category VARCHAR(100) NOT NULL,
      exp_date DATE NOT NULL,
      payment_method VARCHAR(50),
      description TEXT,
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
    );
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(sql)
    cur.close()
    conn.close()

def add_expense(amount, category, exp_date, payment_method='', description=''):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO expenses (amount, category, exp_date, payment_method, description) VALUES (%s,%s,%s,%s,%s)",
        (amount, category, exp_date, payment_method, description)
    )
    conn.commit()
    cur.close()
    conn.close()
    print("Expense added.")

def list_expenses(limit=50):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM expenses ORDER BY exp_date DESC, id DESC LIMIT %s", (limit,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    if not rows:
        print("No expenses found.")
        return
    for r in rows:
        print(f"{r['id']:3} | {r['exp_date']} | {r['category'][:15]:15} | {r['amount']:8} | {r['payment_method'] or '-'} | { (r['description'] or '')[:40]}")

def update_expense(expense_id, **kwargs):
    allowed = ['amount','category','exp_date','payment_method','description']
    sets = []
    values = []
    for k,v in kwargs.items():
        if k in allowed and v is not None:
            sets.append(f"{k} = %s")
            values.append(v)
    if not sets:
        print("Nothing to update.")
        return
    values.append(expense_id)
    sql = f"UPDATE expenses SET {', '.join(sets)} WHERE id = %s"
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(sql, values)
    conn.commit()
    cur.close()
    conn.close()
    print("Expense updated.")

def delete_expense(expense_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM expenses WHERE id = %s", (expense_id,))
    conn.commit()
    cur.close()
    conn.close()
    print("Expense deleted (if existed).")

def monthly_report(year, month):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT category, SUM(amount) as total, COUNT(*) as cnt
        FROM expenses
        WHERE YEAR(exp_date) = %s AND MONTH(exp_date) = %s
        GROUP BY category
        ORDER BY total DESC
    """, (year, month))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    if not rows:
        print("No data for that month.")
        return
    print(f"Report for {year}-{month:02d}")
    grand_total = Decimal('0.00')
    for r in rows:
        print(f"{r['category'][:20]:20} | {r['cnt']:3} items | {r['total']:10}")
        grand_total += r['total'] or Decimal('0.00')
    print("-" * 50)
    print(f"Grand total: {grand_total}")

def parse_date(s):
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except:
        raise ValueError("Date must be YYYY-MM-DD")

def main_menu():
    init_db()
    while True:
        print("\nExpense Tracker - Menu")
        print("1) Add expense")
        print("2) List expenses (latest)")
        print("3) Update expense")
        print("4) Delete expense")
        print("5) Monthly report")
        print("0) Exit")
        choice = input("Choose: ").strip()
        if choice == '1':
            amt = input("Amount (example 299.50): ").strip()
            cat = input("Category (e.g., Groceries, Food, Rent): ").strip()
            d = input("Date (YYYY-MM-DD): ").strip()
            pm = input("Payment method (Card/Cash/UPI): ").strip()
            desc = input("Description (optional): ").strip()
            try:
                add_expense(Decimal(amt), cat, parse_date(d), pm, desc)
            except Exception as e:
                print("Error:", e)
        elif choice == '2':
            n = input("How many rows? (default 50): ").strip() or "50"
            list_expenses(int(n))
        elif choice == '3':
            eid = input("Expense id to update: ").strip()
            amt = input("New amount (leave empty to skip): ").strip() or None
            cat = input("New category (leave empty to skip): ").strip() or None
            d = input("New date YYYY-MM-DD (leave empty to skip): ").strip() or None
            pm = input("New payment method (leave empty to skip): ").strip() or None
            desc = input("New description (leave empty to skip): ").strip() or None
            kwargs = {}
            if amt: kwargs['amount'] = Decimal(amt)
            if cat: kwargs['category'] = cat
            if d: kwargs['exp_date'] = parse_date(d)
            if pm: kwargs['payment_method'] = pm
            if desc: kwargs['description'] = desc
            update_expense(int(eid), **kwargs)
        elif choice == '4':
            eid = int(input("Expense id to delete: ").strip())
            confirm = input("Are you sure? (y/N): ").strip().lower()
            if confirm == 'y':
                delete_expense(eid)
        elif choice == '5':
            y = int(input("Year (e.g., 2025): ").strip())
            m = int(input("Month (1-12): ").strip())
            monthly_report(y, m)
        elif choice == '0':
            print("Bye.")
            break
        else:
            print("Unknown choice.")

if __name__ == "__main__":
    main_menu()
