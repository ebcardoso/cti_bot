from datetime import datetime
from datetime import date

# Converte a data no formato do SUAP em um datetime
def date_parser(date_str):
    months = {
        "Janeiro": "01",
        "Fevereiro": "02",
        "Março": "03",
        "Abril": "04",
        "Maio": "05",
        "Junho": "06",
        "Julho": "07",
        "Agosto": "08",
        "Setembro": "09",
        "Outubro": "10",
        "Novembro": "11",
        "Dezembro": "12"
    }

    day, _, month, _, year, _, timestamp = date_str.split()

    formatted_date = f"{day}/{months[month]}/{year} {timestamp}"
    formatted_datetime = datetime.strptime(formatted_date, "%d/%m/%Y %H:%M")
    return(formatted_datetime)

# Checa se a data do ticket está dentro do período de atualização definido nas env_vars
def should_send_ticket(ticket_date, seconds_to_refresh):
    difference = datetime.now() - date_parser(ticket_date)
    seconds = difference.total_seconds()

    if (seconds <= seconds_to_refresh):
        return(True)
    else:
        return(False)
    
# Verifica se o horário atual é período permitido para operações no BOT
def within_time_range(initial_time, final_time):
    parsed_initial_time = datetime.strptime(f"{date.today()} {initial_time}:00", "%Y-%m-%d %H:%M:%S")
    parsed_final_time = datetime.strptime(f"{date.today()} {final_time}:00", "%Y-%m-%d %H:%M:%S")

    if (datetime.now() > parsed_initial_time) and (datetime.now() < parsed_final_time):
        return True
    return False
