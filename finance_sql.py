import sqlite3
from datetime import datetime

def main():
    connection = get_connection()
    user_input(connection)
    connection.close()


def get_connection():
    connection = sqlite3.connect('finance.db')
    return connection

def user_input(connection):
    while True:
        user_choice = input('Would you like to add or view transactions/balance? To leave the program input (quit) ').lower().strip()

        if user_choice == 'add':
            add_transactions(connection)
            print('Your transaction has been submitted!')
            continue
        elif user_choice == 'view':
            while True:
                transactions = input('Do you want to view either income or spending totals, recent transactions or view full balance? ').lower().strip()

                if transactions == 'income':
                    result = income_category_totals(connection)
                    for category, amount in result:
                        print(f'{category}: £{amount:.2f}')
                elif transactions == 'spending':
                    result = spending_category_totals(connection)
                    for category, amount in result:
                        print(f'{category}: £{amount:.2f}')
                elif transactions == 'balance':
                    total_income, total_spending, total_balance = calculate_balances(connection)
                    print(f'Total income: £{total_income:.2f}\nTotal spending: £{total_spending:.2f}\nTotal balance: £{total_balance:.2f}')
                elif transactions == 'transactions' or transactions == 'recent transactions':
                    result = transaction_history(connection)
                    for date, user_type, category, amount in result:
                        print(f'{date} | {user_type} | {category} | £{amount:.2f}')
                else:
                    print('Choose either income, spending, transactions or balance')
                    continue
                break

        elif user_choice == 'quit':
            break
        else:
            print('Choose either add or view')
            continue


def income_category_totals(connection):
    cursor = connection.cursor()

    cursor.execute("""
                   SELECT category, SUM(amount)
                   FROM transactions
                   WHERE type = 'Income'
                   GROUP BY category;
                   """)

    return cursor.fetchall()

def spending_category_totals(connection):
    cursor = connection.cursor()

    cursor.execute("""
                   SELECT category, SUM(amount)
                   FROM transactions
                   WHERE type = 'Spending'
                   GROUP BY category;
                   """)

    return cursor.fetchall()


def add_transactions(connection):
    while True:
        user_type = input('Type (Income/Spending) ').title().strip()

        if user_type not in ('Income', 'Spending'):
            print('Choose either income or spending')
            continue
        break

    while True:
        try:
            amount = float(input('Amount: £').strip())

            if amount <= 0:
                print('Use a positive value')
                continue
            break
        except ValueError:
            print('Enter a valid number')

    category = input('Category: ').title().strip()

    while True:
        date_input = input('Date (YYYY-MM-DD recommended): ').strip()
        try:
            datetime.strptime(date_input, '%Y-%m-%d')
            break
        except ValueError:
            print('Invalid date. Use YYYY-MM-DD.')


    cursor = connection.cursor()

    cursor.execute("""
                   INSERT INTO transactions
                   (type, amount, category, date)
                   VALUES (?, ?, ?, ?);
                   """,
                   (user_type, amount, category, date_input)
                   )

    connection.commit()


def calculate_balances(connection):
    cursor = connection.cursor()

    cursor.execute("""
                    SELECT SUM(amount)
                    FROM transactions
                    WHERE type = 'Income';
                    """)

    total_income = cursor.fetchone()[0]

    if total_income == None:
        total_income = 0.0
    else:
        total_income = float(total_income)

    cursor.execute("""
                    SELECT SUM(amount)
                    FROM transactions
                    WHERE type = 'Spending';
                    """)

    total_spending = cursor.fetchone()[0]

    if total_spending == None:
        total_spending = 0.0
    else:
        total_spending = float(total_spending)

    total_balance = total_income - total_spending

    return total_income, total_spending, total_balance


def transaction_history(connection):
    cursor = connection.cursor()

    cursor.execute("""
                   SELECT date, type, category, amount
                   FROM transactions
                   ORDER BY date DESC
                   LIMIT 10;
                   """)

    return cursor.fetchall()


if __name__ == "__main__":
    main()
