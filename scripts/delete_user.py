import sqlite3

def delete_user(roll_no):
    conn = sqlite3.connect('d:/Projects/transpo/backend/transpo.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE LOWER(roll_number) = ?", (roll_no.lower(),))
    print(f'Rows deleted: {cursor.rowcount}')
    conn.commit()
    conn.close()

if __name__ == '__main__':
    delete_user('2023bcs0100')
