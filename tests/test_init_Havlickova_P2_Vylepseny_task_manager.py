import mysql.connector


# Testovací databáze byla vytvořena v MySQL Workbench příkazem:
# CREATE DATABASE vylepseny_task_manager_test;


# Funkce pro připojení k testovací databázi MySQL
def create_test_tables(test_databaze = "vylepseny_task_manager_test"):
    conn = mysql.connector.connect(
        host = "localhost",
        user = "root",
        password = "CapoeiraTester2*",
        database = test_databaze 
    )
    cursor = conn.cursor()

    # Odstranění tabulky ukoly, pokud již existuje
    cursor.execute("DROP TABLE IF EXISTS ukoly")

    # Vytvoření testovací tabulky ukoly
    cursor.execute("""
    CREATE TABLE ukoly (
        ukol_id INT PRIMARY KEY AUTO_INCREMENT,
        ukol_nazev VARCHAR(50) NOT NULL,
        ukol_popis VARCHAR(255) NOT NULL,
        ukol_stav ENUM('nezahájeno', 'probíhá', 'hotovo') NOT NULL DEFAULT 'nezahájeno',
        ukol_datum_vytvoreni DATE NOT NULL
        )
        """)
    
    conn.commit()
    cursor.close()
    conn.close()
    print("Testovací tabulka ukoly byla vytvořena.")


if __name__ == "__main__":
    create_test_tables()
