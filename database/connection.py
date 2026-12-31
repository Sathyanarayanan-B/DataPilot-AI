
import pyodbc

SERVER = r"localhost\SQLEXPRESS"
DATABASE = "DataWarehouseAnalytics"

def get_connection():
    connection_string = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={SERVER};"
        f"DATABASE={DATABASE};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )

    connection = pyodbc.connect(connection_string)
    return connection


if __name__ == "__main__":
    try:
        conn = get_connection()
        print("Successfully connected to SQL Server!")

        cursor = conn.cursor()
        cursor.execute("SELECT DB_NAME()")

        print("Connected Database:", cursor.fetchone()[0])

        conn.close()

    except Exception as e:
        print("Database connection failed:", e)
