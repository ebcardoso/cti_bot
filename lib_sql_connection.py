import sqlite3
from datetime import datetime, timedelta

class LibSqlConnection:

    # Inicia a instância do Banco de Dados
    def __init__(self):
        self._db = sqlite3.connect('database.db', check_same_thread = False)
        self._sql = self._db.cursor()
        self._sql.execute("CREATE TABLE IF NOT EXISTS users(chat_id TEXT, is_allowed INTEGER DEFAULT 0)")
        self._sql.execute("CREATE TABLE IF NOT EXISTS tickets(created_at TEXT, ticket_id TEXT, link TEXT, subject TEXT, description TEXT, opener TEXT, opening_date TEXT, sla TEXT, is_sent INTEGER DEFAULT 0)")
        self._db.commit()

    # USERS
    # Armazena o chat_id dos novos usuários do bot
    def store_chat_id(self, chat_id):
        # Verifica se o usuário já está existe, cadastra se ainda não existir
        verification = self._sql.execute(f"SELECT chat_id FROM users WHERE chat_id = '{chat_id}'").fetchone()
        if verification is None:
            self._sql.execute("INSERT INTO users(chat_id) VALUES(?)", ([str(chat_id)]))
            self._db.commit()

    # Deleta o chat_id de um usuário que se desinscreveu
    def delete_chat_id(self, chat_id):
        self._sql.execute("DELETE FROM users WHERE chat_id = (?)", ([str(chat_id)]))
        self._db.commit()

    # Retorna a lista com o ID de todos os usuários cadastrados no bot
    def get_chat_id_list(self):
        list_chat_id = self._sql.execute("SELECT chat_id FROM users WHERE is_allowed=1")
        return [row[0] for row in list_chat_id.fetchall()]

    # Verifica se o usuário que tenta realizar a operação é permitido no bot
    def user_is_allowed(self, chat_id):
        verification = self._sql.execute(f"SELECT chat_id FROM users WHERE chat_id='{chat_id}' and is_allowed=1").fetchone()
        if verification is None:
            return False
        return True

    # TICKETS
    # Armazena um novo ticket no BD
    def save_ticket(self, ticket):
        self._sql.execute("INSERT INTO tickets(created_at, ticket_id, link, subject, description, opener, opening_date, sla) VALUES(?,?,?,?,?,?,?,?)",
                        (datetime.now(), ticket["ticket_id"], ticket["link"], ticket["subject"], ticket["description"], ticket["opener"], ticket["opening_date"], ticket["sla"]))
        self._db.commit()

    # Verifica se um ticket já existe
    def ticket_exists(self, ticket_id):
        verification = self._sql.execute(f"SELECT ticket_id FROM tickets WHERE ticket_id='{ticket_id}'").fetchone()
        if verification is None:
            return False
        return True

    def get_tickets_not_sent(self):
        query = self._sql.execute("SELECT * FROM tickets WHERE is_sent=0")
        columns = [col[0] for col in query.description]
        return [dict(zip(columns, row)) for row in query.fetchall()]

    def set_ticket_as_sent(self, ticket_id):
        self._sql.execute(f"UPDATE tickets SET is_sent=1 WHERE ticket_id='{ticket_id}'")
        self._db.commit()

    def delete_old_tickets(self, seconds_before):
        date_base = datetime.now() - timedelta(seconds=seconds_before)
        self._sql.execute(f"DELETE FROM tickets WHERE created_at < '{date_base}'")
        self._db.commit()
