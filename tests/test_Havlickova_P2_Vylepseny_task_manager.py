import mysql.connector
import pytest
from src.Havlickova_P2_Vylepseny_task_manager import pridat_ukol, aktualizovat_ukol, odstranit_ukol
from tests.test_init_Havlickova_P2_Vylepseny_task_manager import create_test_tables


# Fixture - vytvoření testovací tabulky
@pytest.fixture(scope = "session", autouse = True)
def setup_test_db():
    create_test_tables()


# Fixture - připojení k testovací databázi
@pytest.fixture(scope = "module")
def db_connection():
    conn = mysql.connector.connect(
        host = "localhost",
        user = "root",
        password = "CapoeiraTester2*",
        database = "vylepseny_task_manager_test"
    )
    yield conn
    conn.close()


# Test přidání úkolu - pozitivní případ DB
def test_pridat_ukol_pozitivni_DB(db_connection):
    cursor = db_connection.cursor()

    cursor.execute("INSERT INTO ukoly (ukol_nazev, ukol_popis, ukol_datum_vytvoreni) VALUES (%s, %s, CURDATE())", ("Testovací úkol", "Toto je popis testovacího úkolu."))
    db_connection.commit()

    cursor.execute("SELECT ukol_nazev, ukol_popis FROM ukoly WHERE ukol_nazev = %s", ("Testovací úkol",))
    result = cursor.fetchone()

    cursor.execute("DELETE FROM ukoly WHERE ukol_nazev = %s", ("Testovací úkol",))
    db_connection.commit()

    cursor.close()
    assert result == ("Testovací úkol", "Toto je popis testovacího úkolu.")


# Test přidání úkolu - negativní případ DB (prázdný název)
def test_pridat_ukol_negativni_DB(db_connection):
    cursor = db_connection.cursor()

    with pytest.raises(mysql.connector.Error):
        cursor.execute("INSERT INTO ukoly (ukol_nazev, ukol_popis, ukol_datum_vytvoreni) VALUES (%s, %s, CURDATE())", (None, "Popis bez názvu.")) # Prázdný název úkolu
        db_connection.commit()

    cursor.execute("DELETE FROM ukoly WHERE ukol_popis = %s", ("Popis bez názvu.",))
    db_connection.commit()

    cursor.close()


# Test aktualizace úkolu - pozitivní případ DB
def test_aktualizovat_ukol_pozitivni_DB(db_connection):
    cursor = db_connection.cursor()

    cursor.execute("INSERT INTO ukoly (ukol_nazev, ukol_popis, ukol_datum_vytvoreni) VALUES (%s, %s, CURDATE())", ("Úkol k aktualizaci", "Popis úkolu k aktualizaci."))
    db_connection.commit()

    cursor.execute("SELECT ukol_id FROM ukoly WHERE ukol_nazev = %s", ("Úkol k aktualizaci",))
    ukol_id = cursor.fetchone()[0]

    cursor.execute("UPDATE ukoly SET ukol_stav = %s WHERE ukol_id = %s", ("probíhá", ukol_id))
    db_connection.commit()

    cursor.execute("SELECT ukol_nazev, ukol_popis, ukol_stav FROM ukoly WHERE ukol_id = %s", (ukol_id,))
    result = cursor.fetchone()

    cursor.execute("DELETE FROM ukoly WHERE ukol_id = %s", (ukol_id,))
    db_connection.commit()

    cursor.close()
    assert result == ("Úkol k aktualizaci", "Popis úkolu k aktualizaci.", "probíhá")


# Test aktualizace úkolu - negativní případ DB (neplatná volba stavu aktualizovaného úkolu)
def test_aktualizovat_ukol_negativni_DB(db_connection):
    cursor = db_connection.cursor()

    cursor.execute("INSERT INTO ukoly (ukol_nazev, ukol_popis, ukol_datum_vytvoreni) VALUES (%s, %s, CURDATE())", ("Úkol k aktualizaci", "Popis k aktualizaci."))
    db_connection.commit()

    cursor.execute("SELECT ukol_id FROM ukoly WHERE ukol_nazev = %s", ("Úkol k aktualizaci",))
    ukol_id = cursor.fetchone()[0]

    with pytest.raises(mysql.connector.Error):
        cursor.execute("UPDATE ukoly SET ukol_stav = %s WHERE ukol_id = %s", ("neplatná volba", ukol_id)) # Neplatný stav úkolu
        db_connection.commit()

    cursor.execute("DELETE FROM ukoly WHERE ukol_id = %s", (ukol_id,))
    db_connection.commit()

    cursor.close()


# Test odstranění úkolu - pozitivní případ DB
def test_odstranit_ukol_pozitivni_DB(db_connection):
    cursor = db_connection.cursor()

    cursor.execute("INSERT INTO ukoly (ukol_nazev, ukol_popis, ukol_datum_vytvoreni) VALUES (%s, %s, CURDATE())", ("Úkol k odstranění", "Popis k odstranění."))
    db_connection.commit()

    cursor.execute("SELECT ukol_id FROM ukoly WHERE ukol_nazev = %s", ("Úkol k odstranění",))
    ukol_id = cursor.fetchone()[0]

    cursor.execute("DELETE FROM ukoly WHERE ukol_id = %s", (ukol_id,))
    db_connection.commit()

    cursor.execute("SELECT ukol_id FROM ukoly WHERE ukol_id = %s", (ukol_id,))
    result = cursor.fetchone()

    cursor.close()
    assert result is None


# Test odstranění úkolu - negativní případ DB (neplatné ID odstraňovaného úkolu)
def test_odstranit_ukol_negativni_DB(db_connection):
    cursor = db_connection.cursor()

    cursor.execute("INSERT INTO ukoly (ukol_nazev, ukol_popis, ukol_datum_vytvoreni) VALUES (%s, %s, CURDATE())", ("Úkol k odstranění", "Popis k odstranění."))
    db_connection.commit()

    cursor.execute("SELECT ukol_id FROM ukoly WHERE ukol_nazev = %s", ("Úkol k odstranění",))
    ukol_id = cursor.fetchone()[0]

    with pytest.raises(mysql.connector.Error):
        cursor.execute("DELETE FROM ukoly WHERE ukol_id = %s", ("písmena",))  # Vložení nečíselné hodnoty místo ID čísla
        db_connection.commit()

    cursor.execute("DELETE FROM ukoly WHERE ukol_id = %s", (ukol_id,))
    db_connection.commit()

    cursor.close()


# Test přidání úkolu - pozitivní případ input
def test_pridat_ukol_pozitivni_input(monkeypatch, db_connection):
    inputs = iter(["Testovací úkol", "Toto je testovací popis úkolu."])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    pridat_ukol("vylepseny_task_manager_test")

    cursor = db_connection.cursor()

    cursor.execute("SELECT ukol_nazev, ukol_popis FROM ukoly WHERE ukol_nazev = %s", ("Testovací úkol",))
    result = cursor.fetchone()

    cursor.execute("DELETE FROM ukoly WHERE ukol_nazev = %s", ("Testovací úkol",))
    db_connection.commit()

    cursor.close()
    assert result == ("Testovací úkol", "Toto je testovací popis úkolu.")


# Test přidání úkolu - negativní případ input (prázdný název)
def test_pridat_ukol_negativni_input(monkeypatch, db_connection):
    inputs = iter([None, "Toto je testovací popis úkolu."])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    pridat_ukol("vylepseny_task_manager_test")

    cursor = db_connection.cursor()

    cursor.execute("SELECT ukol_nazev, ukol_popis FROM ukoly WHERE ukol_popis = %s", ("Toto je testovací popis úkolu.",))
    result = cursor.fetchone()

    cursor.execute("DELETE FROM ukoly WHERE ukol_popis = %s", ("Toto je testovací popis úkolu.",))
    db_connection.commit()
    
    cursor.close()
    assert result is None


# Test aktualizace úkolu - pozitivní případ input
def test_aktualizovat_ukol_pozitivni_input(monkeypatch, db_connection):
    cursor = db_connection.cursor()

    cursor.execute("INSERT INTO ukoly (ukol_nazev, ukol_popis, ukol_datum_vytvoreni) VALUES (%s, %s, CURDATE())", ("Úkol k aktualizaci", "Popis k aktualizaci."))
    db_connection.commit()

    cursor.execute("SELECT ukol_id FROM ukoly WHERE ukol_nazev = %s", ("Úkol k aktualizaci",))
    ukol_id = cursor.fetchone()[0]
    
    inputs = iter([str(ukol_id), "probíhá"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    aktualizovat_ukol("vylepseny_task_manager_test")
    db_connection.reconnect()

    cursor.execute("SELECT ukol_nazev, ukol_popis, ukol_stav FROM ukoly WHERE ukol_id = %s", (ukol_id,))
    result = cursor.fetchone()

    cursor.execute("DELETE FROM ukoly WHERE ukol_id = %s", (ukol_id,))
    db_connection.commit()

    cursor.close()
    assert result == ("Úkol k aktualizaci", "Popis k aktualizaci.", "probíhá")


# Test aktualizace úkolu - negativní případ input (neplatná volba stavu aktualizovaného úkolu)
def test_aktualizovat_ukol_negativni_input(monkeypatch, db_connection, capsys):
    cursor = db_connection.cursor()

    cursor.execute("INSERT INTO ukoly (ukol_nazev, ukol_popis, ukol_datum_vytvoreni) VALUES (%s, %s, CURDATE())", ("Úkol k aktualizaci", "Popis k aktualizaci."))
    db_connection.commit()

    cursor.execute("SELECT ukol_id FROM ukoly WHERE ukol_nazev = %s", ("Úkol k aktualizaci",))
    ukol_id = cursor.fetchone()[0]
    
    inputs = iter([str(ukol_id), "neplatná volba", "probíhá"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    aktualizovat_ukol("vylepseny_task_manager_test")
    result = capsys.readouterr()
    rozdeleny_result = result.out.split('\n')
    predposledni_result = rozdeleny_result[-3]

    cursor.execute("DELETE FROM ukoly WHERE ukol_id = %s", (ukol_id,))
    db_connection.commit()

    cursor.close()
    assert predposledni_result == "Neplatný stav úkolu. Zkuste to prosím znovu."


# Test odstranění úkolu - pozitivní případ input
def test_odstranit_ukol_pozitivni_input(monkeypatch, db_connection):
    cursor = db_connection.cursor()

    cursor.execute("INSERT INTO ukoly (ukol_nazev, ukol_popis, ukol_datum_vytvoreni) VALUES (%s, %s, CURDATE())", ("Úkol k odstranění", "Popis k odstranění."))
    db_connection.commit()

    cursor.execute("SELECT ukol_id FROM ukoly WHERE ukol_nazev = %s", ("Úkol k odstranění",))
    ukol_id = cursor.fetchone()[0]

    inputs = iter([str(ukol_id)])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    odstranit_ukol("vylepseny_task_manager_test")
    db_connection.reconnect()

    cursor.execute("SELECT ukol_id FROM ukoly WHERE ukol_id = %s", (ukol_id,))
    result = cursor.fetchone()

    cursor.close()
    assert result is None


# Test odstranění úkolu - negativní případ input (neplatné ID odstraňovaného úkolu)
def test_odstranit_ukol_negativni_input(monkeypatch, db_connection, capsys):
    cursor = db_connection.cursor()

    cursor.execute("INSERT INTO ukoly (ukol_nazev, ukol_popis, ukol_datum_vytvoreni) VALUES (%s, %s, CURDATE())", ("Úkol k odstranění", "Popis k odstranění."))
    db_connection.commit()

    cursor.execute("SELECT ukol_id FROM ukoly WHERE ukol_nazev = %s", ("Úkol k odstranění",))
    ukol_id = cursor.fetchone()[0]

    inputs = iter(["neplatná volba", str(ukol_id)])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    odstranit_ukol("vylepseny_task_manager_test")
    result = capsys.readouterr()
    rozdeleny_result = result.out.split('\n')
    predposledni_result = rozdeleny_result[-3]

    cursor.execute("DELETE FROM ukoly WHERE ukol_id = %s", (ukol_id,))
    db_connection.commit()

    cursor.close()
    assert predposledni_result == "Neplatné ID. Zadané ID musí být číslo. Zkuste to prosím znovu."

