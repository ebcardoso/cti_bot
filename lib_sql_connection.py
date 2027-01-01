import sqlite3
from datetime import datetime, timedelta
from contextlib import closing
from pathlib import Path

class LibSqlConnection:

    # Inicia a instância do Banco de Dados
    def __init__(self):
        self.db_path = Path(__file__).resolve().parent / "database.db"
        with closing(sqlite3.connect(self.db_path)) as db:
            sql = db.cursor()
            sql.execute("CREATE TABLE IF NOT EXISTS users(chat_id TEXT UNIQUE, is_allowed INTEGER DEFAULT 0)")
            sql.execute("CREATE TABLE IF NOT EXISTS tickets(created_at TEXT, ticket_id TEXT UNIQUE, link TEXT, subject TEXT, description TEXT, opener TEXT, opening_date TEXT, sla TEXT, is_sent INTEGER DEFAULT 0)")
            db.commit()

    # USERS
    # Armazena o chat_id dos novos usuários do bot
    def store_chat_id(self, chat_id):
        with closing(sqlite3.connect(self.db_path)) as db:
            sql = db.cursor()
            sql.execute("INSERT OR IGNORE INTO users(chat_id) VALUES(?)", ([str(chat_id)]))
            db.commit()

    # Deleta o chat_id de um usuário que se desinscreveu
    def delete_chat_id(self, chat_id):
        with closing(sqlite3.connect(self.db_path)) as db:
            sql = db.cursor()
            sql.execute("DELETE FROM users WHERE chat_id = (?)", ([str(chat_id)]))
            db.commit()

    # Retorna a lista com o ID de todos os usuários cadastrados no bot
    def get_chat_id_list(self):
        with closing(sqlite3.connect(self.db_path)) as db:
            sql = db.cursor()
            list_chat_id = sql.execute("SELECT chat_id FROM users WHERE is_allowed=1")
            return [row[0] for row in list_chat_id.fetchall()]

    # Verifica se o usuário que tenta realizar a operação é permitido no bot
    def user_is_allowed(self, chat_id):
        with closing(sqlite3.connect(self.db_path)) as db:
            sql = db.cursor()
            verification = sql.execute(
                "SELECT chat_id FROM users WHERE chat_id=? and is_allowed=1",
                (str(chat_id),),
            ).fetchone()
            return False if (verification is None) else True

    # TICKETS
    # Armazena um novo ticket no BD
    def save_ticket(self, ticket):
        with closing(sqlite3.connect(self.db_path)) as db:
            sql = db.cursor()
            sql.execute("INSERT OR IGNORE INTO tickets(created_at, ticket_id, link, subject, description, opener, opening_date, sla) VALUES(?,?,?,?,?,?,?,?)",
                        (datetime.now(), ticket["ticket_id"], ticket["link"], ticket["subject"], ticket["description"], ticket["opener"], ticket["opening_date"], ticket["sla"]))
            db.commit()

    # Verifica se um ticket já existe
    def ticket_exists(self, ticket_id):
        with closing(sqlite3.connect(self.db_path)) as db:
            sql = db.cursor()
            verification = sql.execute(f"SELECT ticket_id FROM tickets WHERE ticket_id='{ticket_id}'").fetchone()
            return False if (verification is None) else True

    def get_tickets_not_sent(self):
        with closing(sqlite3.connect(self.db_path)) as db:
            sql = db.cursor()
            query = sql.execute("SELECT * FROM tickets WHERE is_sent=0")
            columns = [col[0] for col in query.description]
            return [dict(zip(columns, row)) for row in query.fetchall()]

    def set_ticket_as_sent(self, ticket_id):
        with closing(sqlite3.connect(self.db_path)) as db:
            sql = db.cursor()
            sql.execute(f"UPDATE tickets SET is_sent=1 WHERE ticket_id='{ticket_id}'")
            db.commit()

    def delete_old_tickets(self, seconds_before):
        with closing(sqlite3.connect(self.db_path)) as db:
            sql = db.cursor()
            date_base = datetime.now() - timedelta(seconds=seconds_before)
            sql.execute(f"DELETE FROM tickets WHERE created_at < '{date_base}'")
            db.commit()
