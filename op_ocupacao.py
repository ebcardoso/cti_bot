import lib_chrome
import lib_logs
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from bs4 import BeautifulSoup

WAIT_TIMEOUT_SECONDS = 15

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

        # Acessa a área de atendentes
        driver.get("https://suap.ifrn.edu.br/centralservicos/relatorio_atendentes/?grupo_atendimento=30&uo=&atendentes_form=Aguarde...")
        wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div.card h4"))
        )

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
        bot.delete_message(msg.chat.id, message_await.message_id)
        driver.quit()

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