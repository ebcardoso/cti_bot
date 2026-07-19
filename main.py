import time
import telebot
import threading
import lib_date
from lib_sql_connection import LibSqlConnection
from op_chamados import op_chamados
from op_importar import op_importar
from op_ocupacao import op_ocupacao

# Carregando as variáveis de ambiente
env = open('.env', 'r')
env_vars = {
    "token": env.readline().strip(),
    "username": env.readline().strip(),
    "password": env.readline().strip(),
    "allowed_initial_time": env.readline().strip(),
    "allowed_final_time": env.readline().strip(),
}

# Inicia o banco de dados
sql_connection = LibSqlConnection()

# Criando a instâcia do Bot
bot = telebot.TeleBot(env_vars["token"])

# Opções do BOT
# /start
@bot.message_handler(['start'])
def start(msg:telebot.types.Message):
    bot.reply_to(msg, "Bem Vindo ao bot da CTI/JC.")

    # Armazena o ID do novo usuário
    try:
        sql_connection.store_chat_id(msg.chat.id)
    except Exception as e:
        print(f"Error: {e}")

# /unsubscribe
@bot.message_handler(['unsubscribe'])
def unsubscribe(msg:telebot.types.Message):
    # Deletar o id de quem se desinscreve do bot
    try:
        sql_connection.delete_chat_id(msg.chat.id)
    except Exception as e:
        print(f"Error: {e}")

# /importar <numero-do-ticket>
@bot.message_handler(['importar'])
def importar(msg:telebot.types.Message):
    if check_permissions(msg.chat.id) is False:
        return

    op_importar(bot, msg, env_vars)

# /ocupacao
@bot.message_handler(['ocupacao'])
def ocupacao(msg:telebot.types.Message):
    if check_permissions(msg.chat.id) is False:
        return

    op_ocupacao(bot, msg, env_vars)

# Métodos auxiliares
# Faz a verificação de tickets a cada 10 minutos
def refresh_new_tickets():
    while(True):
        print("chegou aqui")
        print(lib_date.within_time_range(env_vars["allowed_initial_time"], env_vars["allowed_final_time"]))
        if lib_date.within_time_range(env_vars["allowed_initial_time"], env_vars["allowed_final_time"]) is True:
            chats_id = sql_connection.get_chat_id_list()
            op_chamados(bot, chats_id, env_vars)
        time.sleep(600) # Nova verificação em 10 minutos

# Cria nova thread para fazer a busca de chamados
thread_refresh = threading.Thread(
    target=refresh_new_tickets,
    daemon=True
)
thread_refresh.start()

# Checagem das permissões para utilizar o bot
def check_permissions(chat_id):
    # Verifica se o usuário é permitido no bot
    try:
        if sql_connection.user_is_allowed(chat_id) is False:
            return False
    except Exception as e:
        print(f"Error: {e}")
        return False
    
    # Verifica se está no horário permitido
    if lib_date.within_time_range(env_vars["allowed_initial_time"], env_vars["allowed_final_time"]) is False:
        return False
    
    return True

print("Bot Iniciado!")
bot.infinity_polling()
