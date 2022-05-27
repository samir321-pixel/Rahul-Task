# f = open('book.csv', 'w')
# cursor.copy_from(f, 'app1_book', sep=',')
# f.close()
# cursor.execute('book.csv')
# connection.commit()
import csv
import psycopg2
from csv import reader
from psycopg2 import Error
conn = psycopg2.connect("host=localhost dbname=postgres user=postgres password=Suman@123 port=5433")
cur = conn.cursor()
with open('book.csv', 'r') as f:
    print("Hello")
    next(f) # Skip the header row.
    reader = reader(f)
    for row in f:
        # print(row)
        print(row[1],type(row))
    postgres_insert_query = """INSERT INTO app1_book (id, name, author, price)
                        VALUES (%s, %s, %s, %s)"""
    record_to_insert = (8,'Arts','Unknown',1750)
    cur.execute(postgres_insert_query,record_to_insert)
    conn.commit()

# create_table_query = ("INSERT into app1_book (id, name, author, price)"
# "values ((6,'Arts','Unknown',1750),(7,'Commerce','Someone',1650)"),

# with open('book.csv', 'r') as f:
#     for record in row:
#         
#         cur.copy_from(f, 'app1_book', sep=',')
