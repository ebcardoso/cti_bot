import lib_chrome
import lib_logs
import lib_suap
from bs4 import BeautifulSoup

def op_importar(bot, msg, env_vars):
    message_await = bot.reply_to(msg, "Aguarde enquanto buscamos o chamado...")
    lib_logs.print_log("-----Iniciando busca do chamado")

    # Instância do navegador
    try:
        driver = lib_chrome.start_driver()
    except Exception as e:
        lib_logs.save_error_log(str(e))
        lib_logs.print_log("-----Falha ao buscar o chamado")
        bot.delete_message(msg.chat.id, message_await.message_id)
        return

    try:
        # Extraindo o número do ticket
        _, ticket_id = msg.text.split()

        # Login no SUAP
        wait = lib_suap.login_suap(driver, env_vars)

        # Acessa a página do chamado
        lib_suap.page_ticket_details(driver, wait, ticket_id)

        # Obtendo o html e extraindo as informações do chamado
        html = driver.page_source
        ticket = _extract_ticket(html, ticket_id)

        # Envio da resposta para o usuário
        response = _format_ticket_message(ticket)
        bot.send_message(msg.chat.id, response)
        lib_logs.print_log("-----Busca do chamado concluída")
    except Exception as e:
        lib_logs.save_error_log(str(e))
        lib_logs.print_log("-----Falha ao buscar o chamado")
    finally:
        bot.delete_message(msg.chat.id, message_await.message_id)
        driver.quit()

# Métodos locais
def _extract_ticket(html, ticket_id):
    soup = BeautifulSoup(html, "html.parser")
    ticket = {
        "link": "https://suap.ifrn.edu.br/centralservicos/chamado/" + ticket_id,
    }

    ticket_type = soup.find("button", class_="accordion-button").get_text()
    ticket["type"] = ticket_type.lstrip().rstrip()

    div_description = soup.find("div", class_="flex-basis-100")
    ticket["description"] = div_description.find("dd").get_text()

    ticket["opener"] = soup.find("a", class_="popup-user-trigger").get_text()
    return ticket

def _format_ticket_message(ticket):
    return (
        "⚠️CHAMADO⚠️"
        f"\n\n- Tipo: {ticket['type']}."
        f"\n- Descrição: {ticket['description']}"
        f"\n\n- Interessado: {ticket['opener']}"
        f"\n\n{ticket['link']}"
    )
