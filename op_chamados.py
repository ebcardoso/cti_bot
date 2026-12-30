import lib_chrome
import lib_logs
from lib_date import should_send_ticket
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from bs4 import BeautifulSoup

WAIT_TIMEOUT_SECONDS = 15

def op_chamados(bot, chat_id_list, env_vars, sql_connection):
    lib_logs.print_log("-----Iniciando Verificação de Chamados")

    # Instância do navegador
    try:
        driver = lib_chrome.start_driver()
    except Exception as e:
        lib_logs.save_error_log(str(e))
        lib_logs.print_log("-----Falha ao Realizar Verificacao")
        return

    try:
        # Acessa a página de login do SUAP
        driver.get("https://suap.ifrn.edu.br/accounts/login/")
        wait = WebDriverWait(driver, WAIT_TIMEOUT_SECONDS)

        # Preenche os campos do login
        username_field = wait.until(
            EC.visibility_of_element_located((By.NAME, "username"))
        )
        password_field = wait.until(
            EC.visibility_of_element_located((By.NAME, "password"))
        )
        username_field.send_keys(env_vars["username"])
        password_field.send_keys(env_vars["password"])

        # Clica no botão de login
        btn = wait.until(EC.element_to_be_clickable((By.CLASS_NAME, "success")))
        btn.click()
        wait.until(EC.invisibility_of_element_located((By.NAME, "username")))

        # Acessa a área de chamados
        driver.get("https://suap.ifrn.edu.br/centralservicos/listar_chamados_suporte/")
        wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div.general-box"))
        )

        # Extraindo os chamados
        html = driver.page_source
        tickets_list = _extract_tickets(html)

        # Armazenando no buffer
        _store_tickets_in_buffer(tickets_list, env_vars, sql_connection)

        # Busca os tickets que ainda não foram enviados
        tickets_not_sent = sql_connection.get_tickets_not_sent()

        # Envia os tickets aos usuários cadastrados e marca como enviado no Banco de Dados
        for ticket in tickets_not_sent:
            for chat_id in chat_id_list:
                response = _format_ticket_message(ticket)
                bot.send_message(chat_id, response)
                sql_connection.set_ticket_as_sent(ticket["ticket_id"])

        # Imprimindo Log
        lib_logs.print_log("---Chamados Analisados: "+str(len(tickets_list)))
        lib_logs.print_log("---Chamados Enviados: "+str(len(tickets_not_sent)))

        lib_logs.print_log("-----Verificação Concluída")
    except Exception as e:
        lib_logs.save_error_log(str(e))
        lib_logs.print_log("-----Falha ao Realizar Verificação")
    finally:
        driver.quit()

# Métodos Locais
def _extract_tickets(html):
    soup = BeautifulSoup(html, "html.parser")
    tickets_scrap = soup.find_all("div", class_="general-box")

    tickets_list = []
    for ticket_scrap in tickets_scrap:
        link = "https://suap.ifrn.edu.br" + ticket_scrap.find("a").get("href")
        ticket_id = link.split("/")[-2]
        ticket_data = [
            item.find("dd").get_text()
            for item in ticket_scrap.find_all("div", class_="list-item")
        ]

        tickets_list.append({
            "link": link,
            "subject": ticket_scrap.find("strong").get_text(),
            "description": ticket_scrap.find("p").get_text(),
            "opener": ticket_data[0],
            "opening_date": ticket_data[1],
            "sla": ticket_data[2],
            "ticket_id": ticket_id,
        })

    return tickets_list

def _store_tickets_in_buffer(tickets_list, env_vars, sql_connection):
    for ticket in tickets_list:
        # Verifica se o chamado foi aberto dentro do range do buffer
        # E verifica se o chamado já foi salvo no buffer
        if (should_send_ticket(ticket["opening_date"], env_vars["seconds_to_buffer"])):
            if sql_connection.ticket_exists(ticket["ticket_id"]) is False:
                sql_connection.save_ticket(ticket)

def _format_ticket_message(ticket):
    return (
        "⚠️NOVO CHAMADO⚠️"
        f"\n\n- Tipo: {ticket['subject']}."
        f"\n- Descrição: {ticket['description']}"
        f"\n\n- Interessado: {ticket['opener']}"
        f"\n- Data de Abertura: {ticket['opening_date']}"
        f"\n\n{ticket['link']}"
    )
