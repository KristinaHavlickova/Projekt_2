import mysql.connector


# Databáze byla vytvořena v MySQL Workbench příkazem:
# CREATE DATABASE vylepseny_task_manager;


# Funkce pro připojení k databázi MySQL
def pripojeni_db(databaze = "vylepseny_task_manager"):
    try:
        conn = mysql.connector.connect(
            host = "localhost",
            user = "root",
            password = "CapoeiraTester2*",
            database = databaze
        )
        print("Připojení k databázi bylo úspěšné.")
    except mysql.connector.Error as err:
        print(f"Chyba při připojování: {err}")
        exit(1)

    return conn


# Funkce pro vytvoření tabulky v databázi, pokud ještě neexistuje
def vytvoreni_tabulky(databaze = "vylepseny_task_manager"):
    conn = pripojeni_db(databaze)
    cursor = conn.cursor()

    try:
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS ukoly (
            ukol_id INT PRIMARY KEY AUTO_INCREMENT,
            ukol_nazev VARCHAR(50) NOT NULL,
            ukol_popis VARCHAR(255) NOT NULL,
            ukol_stav ENUM('nezahájeno', 'probíhá', 'hotovo') NOT NULL DEFAULT 'nezahájeno',
            ukol_datum_vytvoreni DATE NOT NULL
        )
        """)

        conn.commit()
        print("Tabulka ukoly pro Vylepšený task manager byla úspěšně vytvořena nebo již existuje.")
    except mysql.connector.Error as err:
        print(f"Chyba při vytváření tabulky: {err}")

    cursor.close()
    conn.close()


# Funkce pro přidání úkolu
def pridat_ukol(databaze = "vylepseny_task_manager"):
    nazev = input("Zadejte název úkolu: ")
    popis = input("Zadejte popis úkolu: ")

    while nazev == "" or popis == "":
        print("Název ani popis úkolu nesmí být prázdné.")
        nazev = input("Zadejte název úkolu znovu: ")
        popis = input("Zadejte popis úkolu znovu: ")

    conn = pripojeni_db(databaze)
    cursor = conn.cursor()

    try:
        cursor.execute("INSERT INTO ukoly (ukol_nazev, ukol_popis, ukol_datum_vytvoreni) VALUES (%s, %s, CURDATE())", (nazev, popis))
        conn.commit()
        print("Úkol byl úspěšně přidán do Vylepšeného task manageru.")
    except mysql.connector.Error as err:
        print(f"Chyba při přidávání úkolu: {err}")

    cursor.close()
    conn.close()


# Funkce pro zobrazení všech úkolů
def zobrazit_ukoly(databaze = "vylepseny_task_manager"):
    conn = pripojeni_db(databaze)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT ukol_id, ukol_nazev, ukol_popis, ukol_stav FROM ukoly WHERE ukol_stav != 'hotovo'")

        ukoly = cursor.fetchall()
        if not ukoly:
            print("\nŽádné úkoly k zobrazení ve Vylepšeném task manageru.")
            return
        else:
            print("\nSeznam úkolů ve Vylepšeném task manageru:")
            for ukol in ukoly:
                print(f"ID úkolu: {ukol[0]}, Název: {ukol[1]}, Popis: {ukol[2]}, Stav: {ukol[3]}") 
    except mysql.connector.Error as err:
        print(f"Chyba při zobrazování úkolů: {err}")

    cursor.close()
    conn.close()


# Funkce pro změnu stavu úkolu
def aktualizovat_ukol(databaze = "vylepseny_task_manager"):
    conn = pripojeni_db(databaze)
    cursor = conn.cursor() 

    try:
        cursor.execute("SELECT ukol_id, ukol_nazev, ukol_stav FROM ukoly WHERE ukol_stav != 'hotovo'")

        ukoly = cursor.fetchall()
        if not ukoly:
            print("\nŽádné úkoly k aktualizaci ve Vylepšeném task manageru.")
            return
        else:
            print("\nVyberte úkol, který chcete aktualizovat:")
            for ukol in ukoly:
                print(f"ID úkolu: {ukol[0]}, Název: {ukol[1]}, Stav: {ukol[2]}")
                
        while True:
            aktualizovany_ukol_id = input("Zadejte ID úkolu, který chcete aktualizovat: ")
            if aktualizovany_ukol_id.isdigit():
                aktualizovany_ukol_id = int(aktualizovany_ukol_id)
                if any(ukol[0] == aktualizovany_ukol_id for ukol in ukoly):
                    break
                else:
                    print("Zadané ID nebylo nalezeno. Zkuste to prosím znovu.")
            else:
                print("Neplatné ID. Zadané ID musí být číslo. Zkuste to prosím znovu.")

        while True:
            novy_stav = input("Zadejte nový stav úkolu (probíhá, hotovo): ").lower()
            if novy_stav in ['probíhá', 'hotovo']:
                break
            else:
                print("Neplatný stav úkolu. Zkuste to prosím znovu.")
                
        cursor.execute("UPDATE ukoly SET ukol_stav = %s WHERE ukol_id = %s", (novy_stav, aktualizovany_ukol_id))

        conn.commit()
        print("Stav úkolu ve Vylepšeném task manageru byl úspěšně aktualizován.")
    except mysql.connector.Error as err:
        print(f"Chyba při aktualizaci úkolu: {err}")

    cursor.close()
    conn.close()


# Funkce pro odstranění úkolu
def odstranit_ukol(databaze = "vylepseny_task_manager"):
    conn = pripojeni_db(databaze)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT ukol_id, ukol_nazev, ukol_popis, ukol_stav, ukol_datum_vytvoreni FROM ukoly")

        ukoly = cursor.fetchall()
        if not ukoly:
            print("\nŽádné úkoly k odstranění ve Vylepšeném task manageru.")
            return
        else:
            print("\nVyberte úkol, který chcete odstranit:")
            for ukol in ukoly:
                print(f"ID úkolu: {ukol[0]}, Název: {ukol[1]}, Popis: {ukol[2]}, Stav: {ukol[3]}, Datum vytvoření: {ukol[4]}")

        while True:
            odstraneny_ukol_id = input("Zadejte ID úkolu, který chcete odstranit: ")
            if odstraneny_ukol_id.isdigit():
                odstraneny_ukol_id = int(odstraneny_ukol_id)
                if any(ukol[0] == odstraneny_ukol_id for ukol in ukoly):
                    break
                else:
                    print("Zadané ID nebylo nalezeno. Zkuste to prosím znovu.")
            else:
                print("Neplatné ID. Zadané ID musí být číslo. Zkuste to prosím znovu.")

        cursor.execute("DELETE FROM ukoly WHERE ukol_id = %s", (odstraneny_ukol_id,))

        conn.commit()
        print("Úkol byl úspěšně odstraněn z Vylepšeného task manageru.")
    except mysql.connector.Error as err:
        print(f"Chyba při odstraňování úkolu: {err}")

    cursor.close()
    conn.close()


# Funkce hlavní nabídky (hlavní menu)
def hlavni_menu():
    while True:
        print("\nVylepšený task manager - vyberte jednu z možností:")
        print("1. Přidat úkol")
        print("2. Zobrazit úkoly")
        print("3. Aktualizovat úkol")
        print("4. Odstranit úkol")
        print("5. Ukončit program")

        volba = input("Zadejte číslo Vaší volby: ")

        if volba == '1':
            pridat_ukol()
        elif volba == '2':
            zobrazit_ukoly()
        elif volba == '3':
            aktualizovat_ukol()
        elif volba == '4':
            odstranit_ukol()
        elif volba == '5':
            print("Ukončuji program.")
            break
        else:
            print("Neplatná volba, zkuste to prosím znovu.")


if __name__ == "__main__":
    vytvoreni_tabulky()
    hlavni_menu()

