import mysql.connector
from mysql.connector import Error

try:
    connection = mysql.connector.connect(
        host='localhost',
        user='root',
        password='vada/228',
        database='auto_parts_db'
    )
    
    cursor = connection.cursor(dictionary=True)
    
    print("=== ПРОВЕРКА СТРУКТУРЫ БАЗЫ ДАННЫХ ===")
    
    # Проверяем таблицу categories
    print("\n1. Таблица 'categories':")
    cursor.execute("DESCRIBE categories")
    for column in cursor.fetchall():
        print(f"  {column['Field']} - {column['Type']}")
    
    # Показываем данные
    cursor.execute("SELECT * FROM categories LIMIT 3")
    print("  Данные:", cursor.fetchall())
    
    # Проверяем таблицу suppliers
    print("\n2. Таблица 'suppliers':")
    cursor.execute("DESCRIBE suppliers")
    for column in cursor.fetchall():
        print(f"  {column['Field']} - {column['Type']}")
    
    # Проверяем таблицу cars
    print("\n3. Таблица 'cars':")
    cursor.execute("DESCRIBE cars")
    for column in cursor.fetchall():
        print(f"  {column['Field']} - {column['Type']}")
    
    cursor.close()
    connection.close()
    
except Error as e:
    print(f"Ошибка: {e}")