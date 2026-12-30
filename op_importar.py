import lib_chrome
import lib_logs
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from bs4 import BeautifulSoup

WAIT_TIMEOUT_SECONDS = 15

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

        # Acessa a página do chamado
        driver.get("https://suap.ifrn.edu.br/centralservicos/chamado/"+ticket_id)

        # Espera carregar os elementos da página do chamado
        wait.until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "button.accordion-button")
            )
        )
        wait.until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "div.flex-basis-100 dd")
            )
        )
        wait.until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "a.popup-user-trigger")
            )
        )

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
