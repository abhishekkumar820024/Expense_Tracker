from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
import os
from datetime import datetime, date
from collections import defaultdict

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), 'expenses.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                date TEXT NOT NULL,
                note TEXT
            )
        ''')
        conn.commit()

init_db()

CATEGORIES = ['Food', 'Transport', 'Shopping', 'Health', 'Entertainment', 'Bills', 'Education', 'Other']

@app.route('/')
def index():
    with get_db() as conn:
        expenses = conn.execute('SELECT * FROM expenses ORDER BY date DESC, id DESC').fetchall()
        total = conn.execute('SELECT COALESCE(SUM(amount), 0) as total FROM expenses').fetchone()['total']
        
        # Category breakdown
        cat_data = conn.execute(
            'SELECT category, SUM(amount) as total FROM expenses GROUP BY category ORDER BY total DESC'
        ).fetchall()
        
        # Monthly totals (last 6 months)
        monthly = conn.execute('''
            SELECT strftime('%Y-%m', date) as month, SUM(amount) as total
            FROM expenses
            GROUP BY month
            ORDER BY month DESC
            LIMIT 6
        ''').fetchall()

    return render_template('index.html',
        expenses=expenses,
        total=total,
        categories=CATEGORIES,
        cat_data=cat_data,
        monthly=monthly,
        today=date.today().isoformat()
    )

@app.route('/add', methods=['POST'])
def add_expense():
    title = request.form.get('title', '').strip()
    amount = request.form.get('amount', '0')
    category = request.form.get('category', 'Other')
    exp_date = request.form.get('date', date.today().isoformat())
    note = request.form.get('note', '').strip()

    try:
        amount = float(amount)
        if not title or amount <= 0:
            return redirect(url_for('index'))
    except ValueError:
        return redirect(url_for('index'))

    with get_db() as conn:
        conn.execute(
            'INSERT INTO expenses (title, amount, category, date, note) VALUES (?, ?, ?, ?, ?)',
            (title, amount, category, exp_date, note)
        )
        conn.commit()
    return redirect(url_for('index'))

@app.route('/delete/<int:expense_id>', methods=['POST'])
def delete_expense(expense_id):
    with get_db() as conn:
        conn.execute('DELETE FROM expenses WHERE id = ?', (expense_id,))
        conn.commit()
    return redirect(url_for('index'))

@app.route('/edit/<int:expense_id>', methods=['GET', 'POST'])
def edit_expense(expense_id):
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        amount = float(request.form.get('amount', 0))
        category = request.form.get('category', 'Other')
        exp_date = request.form.get('date')
        note = request.form.get('note', '').strip()
        with get_db() as conn:
            conn.execute(
                'UPDATE expenses SET title=?, amount=?, category=?, date=?, note=? WHERE id=?',
                (title, amount, category, exp_date, note, expense_id)
            )
            conn.commit()
        return redirect(url_for('index'))

    with get_db() as conn:
        expense = conn.execute('SELECT * FROM expenses WHERE id = ?', (expense_id,)).fetchone()
    return render_template('edit.html', expense=expense, categories=CATEGORIES)

if __name__ == '__main__':
    app.run(debug=True, port=5050)