import sqlite3
import pytest
from finance_sql import calculate_balances, transaction_history


@pytest.fixture

def db_connection():
    connection = sqlite3.connect(':memory:')

    cursor = connection.cursor()

    cursor.execute("""
                CREATE TABLE transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT,
                date TEXT NOT NULL
                );
                """)

    connection.commit()
    yield connection
    connection.close()


def test_calculate_balances_income_totals(db_connection):
    cursor = db_connection.cursor()

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES ('Income', 350.0, 'bonus', 2026-01-26);
                   """)

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES ('Income', 350.0, 'salary', 2026-01-30);
                   """)

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES ('Income', 20.0, 'owed money', 2026-02-04);
                   """)

    db_connection.commit()

    total_income, total_spending, total_balance = calculate_balances(db_connection)

    assert total_income == 720.0
    assert total_spending == 0.0
    assert total_balance == 720.0


def test_calculate_balances_total_spending(db_connection):
    cursor = db_connection.cursor()

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES ('Spending', 250.0, 'groceries', 2026-01-26);
                   """)

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES ('Spending', 350.0, 'bills', 2026-01-30);
                   """)

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES ('Spending', 20.0, 'phone bill', 2026-02-04);
                   """)

    db_connection.commit()

    total_income, total_spending, total_balance = calculate_balances(db_connection)

    assert total_income == 0.0
    assert total_spending == 620.0
    assert total_balance == -620.0


def test_calculate_balances_no_transactions(db_connection):
    total_income, total_spending, total_balance = calculate_balances(db_connection)

    assert total_income == 0.0
    assert total_spending == 0.0
    assert total_balance == 0.0


def test_transaction_history_order_dates(db_connection):
    cursor = db_connection.cursor()

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES ('Income', 250.0, 'bonus', '2026-01-26');
                   """)

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES ('Spending', 350.0, 'bills', '2026-01-30');
                   """)

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES ('Spending', 20.0, 'phone bill', '2026-02-04');
                   """)

    db_connection.commit()

    results = transaction_history(db_connection)

    closest_date = results[0][0]

    assert closest_date == '2026-02-04'


def test_transaction_history_limit_10(db_connection):
    cursor = db_connection.cursor()

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES ('Income', 650.0, 'Salary', 2026-01-01);
                   """)

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES ('Spending', 150.0, 'Groceries', 2026-01-02);
                   """)

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES ('Income', 200.0, 'Bonus', 2026-01-03);
                   """)

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES ('Spending', 250.0, 'groceries', 2026-01-26);
                   """)

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES ('Spending', 350.0, 'bills', 2026-01-30);
                   """)

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES ('Spending', 20.0, 'phone bill', 2026-02-04);
                   """)

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES ('Income', 250.0, 'bonus', '2026-01-26');
                   """)

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES ('Spending', 350.0, 'bills', '2026-01-30');
                   """)

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES ('Spending', 20.0, 'phone bill', '2026-02-04');
                   """)

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES ('Income', 350.0, 'bonus', 2026-01-26);
                   """)

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES ('Income', 350.0, 'salary', 2026-01-30);
                   """)

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES ('Income', 20.0, 'owed money', 2026-02-04);
                   """)

    results = transaction_history(db_connection)

    assert len(results) == 10
