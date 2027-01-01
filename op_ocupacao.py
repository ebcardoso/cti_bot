import lib_chrome
import lib_logs
import lib_suap
from bs4 import BeautifulSoup

def op_ocupacao(bot, msg, env_vars):
    message_await = bot.reply_to(msg, "Aguarde enquanto buscamos as informações...")
    lib_logs.print_log("-----Buscando ocupação atual do setor")

    # Instância do navegador
    try:
        driver = lib_chrome.start_driver()
    except Exception as e:
        lib_logs.save_error_log(str(e))
        lib_logs.print_log("-----Falha ao buscar as informações")
        bot.delete_message(msg.chat.id, message_await.message_id)
        return

    try:
        # Login no SUAP
        wait = lib_suap.login_suap(driver, env_vars)

        # Acessa a área de atendentes
        lib_suap.page_report_attendants(driver, wait)

        # Extraindo os atendentes e montando a resposta
        html = driver.page_source
        people_list = _extract_people(html)

        # Envio da resposta para o usuário
        response = _format_occupancy_message(people_list)
        bot.send_message(msg.chat.id, response)
        lib_logs.print_log("-----Verificação finalizada")
    except Exception as e:
        lib_logs.save_error_log(str(e))
        lib_logs.print_log("-----Erro ao buscar ocupaçao do setor")
    finally:
        driver.quit()
        bot.delete_message(msg.chat.id, message_await.message_id)

# Métodos Locais
def _extract_people(html):
    soup = BeautifulSoup(html, "html.parser")
    people_scrap = soup.find_all("div", class_="card")

    people_list = []
    for person in people_scrap:
        name_content = person.find("h4").get_text().split()
        name = f"{name_content[0]} {name_content[-1]}"

        number_current_tickets = "0"
        number_content = person.find("a")
        if number_content is not None:
            number_current_tickets = number_content.get_text().split()[0]

        people_list.append({
            "name": name,
            "number_of_tickets": number_current_tickets
        })

    return people_list

def _format_occupancy_message(people_list):
    response = "Número de chamados em atendimento:"
    for person in people_list:
        response += (
            f"\n- {person['name'].title()}: {person['number_of_tickets']}"
        )
    return response