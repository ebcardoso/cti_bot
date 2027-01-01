# Métodos externos
import os
import threading
import time
import telebot
from dotenv import load_dotenv

# Métodos locais
import lib_date
import lib_logs
from lib_sql_connection import LibSqlConnection
from op_chamados import op_chamados
from op_importar import op_importar
from op_ocupacao import op_ocupacao

# Classe principal do bot
class main:
    def __init__(self):
        self.env_vars = self._load_env_vars()

        self.sql_connection = LibSqlConnection()
        self.bot = telebot.TeleBot(self.env_vars["token"])
        self._register_handlers()

    def _load_env_vars(self):
        load_dotenv() # Loading environment variables from .env file

        env_keys = {
            "token": "TELEGRAM_BOT_TOKEN",
            "username": "CTI_USERNAME",
            "password": "CTI_PASSWORD",
            "allowed_initial_time": "ALLOWED_INITIAL_TIME",
            "allowed_final_time": "ALLOWED_FINAL_TIME",
            "seconds_to_refresh": "SECONDS_TO_REFRESH",
            "seconds_to_buffer": "SECONDS_TO_BUFFER",
        }
        missing_keys = [key for key in env_keys.values() if os.getenv(key) is None]
        if missing_keys:
            raise RuntimeError(
                f"Variáveis ausentes no arquivo .env: {', '.join(missing_keys)}"
            )

        env_vars = {
            key: os.environ[env_key] for key, env_key in env_keys.items()
        }
        env_vars["seconds_to_refresh"] = int(env_vars["seconds_to_refresh"])
        env_vars["seconds_to_buffer"] = int(env_vars["seconds_to_buffer"])
        return env_vars

    def _register_handlers(self):
        self.bot.message_handler(["start"])(self.start)
        self.bot.message_handler(["unsubscribe"])(self.unsubscribe)
        self.bot.message_handler(["importar"])(self.importar)
        self.bot.message_handler(["ocupacao"])(self.ocupacao)

    # Commando -> "start"
    def start(self, msg: telebot.types.Message):
        self.bot.reply_to(msg, "Bem Vindo ao bot da CTI/JC.")

        try:
            self.sql_connection.store_chat_id(msg.chat.id)
        except Exception as error:
            lib_logs.save_error_log(str(error))

    # Commando -> "unsubscribe"
    def unsubscribe(self, msg: telebot.types.Message):
        try:
            self.sql_connection.delete_chat_id(msg.chat.id)
        except Exception as error:
            lib_logs.save_error_log(str(error))

    # Commando -> "importar"
    def importar(self, msg: telebot.types.Message):
        if self.can_use_bot(msg.chat.id):
            op_importar(self.bot, msg, self.env_vars)

    # Commando -> "ocupacao"
    def ocupacao(self, msg: telebot.types.Message):
        if self.can_use_bot(msg.chat.id):
            op_ocupacao(self.bot, msg, self.env_vars)

    #################
    # Métodos locais
    def refresh_new_tickets(self):
        while True:
            if lib_date.within_time_range(
                self.env_vars["allowed_initial_time"],
                self.env_vars["allowed_final_time"],
            ):
                # Exclui os chamados mais antigos
                self.sql_connection.delete_old_tickets(self.env_vars["seconds_to_buffer"])

                # Busca os usuários permitidos no bot
                chats_id = self.sql_connection.get_chat_id_list()

                # Thread que busca os chamados novos e envia aos usuários cadastrados
                thread_find_tickets = threading.Thread(
                    target=op_chamados,
                    args=(self.bot, chats_id, self.env_vars),
                    daemon=True,
                )
                thread_find_tickets.start()

            time.sleep(self.env_vars["seconds_to_refresh"])

    def can_use_bot(self, chat_id):
        # Verifica se o horário atual está dentro do intervalo permitido
        if not lib_date.within_time_range(
            self.env_vars["allowed_initial_time"],
            self.env_vars["allowed_final_time"],
        ):
            return False

        # Verifica se o usuário está cadastrado e autorizado a usar o bot
        try:
            return self.sql_connection.user_is_allowed(chat_id)
        except Exception as error:
            lib_logs.save_error_log(str(error))
            return False

    def run(self):
        thread_refresh = threading.Thread(
            target=self.refresh_new_tickets,
            daemon=True,
        )
        thread_refresh.start()

        print("Bot Iniciado!")
        self.bot.infinity_polling()


if __name__ == "__main__":
    main().run()
