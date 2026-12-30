
# CTI BOT

Bot para acompanhar os chamados da CTI no Telegram.

# Requisitos

```
# python local environment
python3 -m venv local_env
source local_env/bin/activate

# required libraries
pip3 install selenium beautifulsoup4 telebot python-dotenv
```

# Configuração

Crie um arquivo `.env` na raiz do projeto com as seguintes variáveis:

```
TELEGRAM_BOT_TOKEN=seu-token-do-telegram
CTI_USERNAME=seu-usuario-suap
CTI_PASSWORD=sua-senha-suap
ALLOWED_INITIAL_TIME=08:00 #Hora inicial do intervalo de execução do bot
ALLOWED_FINAL_TIME=18:00 #Hora final do intervalo de execução do bot
SECONDS_TO_REFRESH=600 #Intervalo de segundos para atualizar os chamados
SECONDS_TO_BUFFER=86400 #Intervalo de segundos para salvar no buffer
```

# Comandos
- **/start** - Cadastrar-se no bot.
- **/unsubscribe** - Desinscrever-se do bot.
- **/importar [id_chamado]** - Importar um chamado a partir do seu ID.
- **/ocupacao** - Mostrar a ocupação atual da equipe de trabalho.
