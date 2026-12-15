import sqlite3

conn = sqlite3.connect("blood_bank.db")
cursor = conn.cursor()

cursor.execute("""
UPDATE blood_stock
SET quantity = quantity - 2
WHERE blood_group = 'O+' AND quantity = 18
""")

cursor.execute("""
UPDATE blood_stock
SET quantity = quantity - 1
WHERE blood_group = 'B+' AND quantity = 9
""")

conn.commit()

cursor.execute("SELECT blood_group, quantity FROM blood_stock")
print(cursor.fetchall())

conn.close()