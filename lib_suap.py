from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

URL_SUAP = "https://suap.ifrn.edu.br/"
WAIT_TIMEOUT_SECONDS = 15

def login_suap(driver, env_vars):
    driver.get(URL_SUAP + "accounts/login/")
    wait = WebDriverWait(driver, WAIT_TIMEOUT_SECONDS)

    username_field = wait.until(
        EC.visibility_of_element_located((By.NAME, "username"))
    )
    password_field = wait.until(
        EC.visibility_of_element_located((By.NAME, "password"))
    )
    username_field.send_keys(env_vars["username"])
    password_field.send_keys(env_vars["password"])

    btn = wait.until(EC.element_to_be_clickable((By.CLASS_NAME, "success")))
    btn.click()
    wait.until(EC.invisibility_of_element_located((By.NAME, "username")))

    return wait

# op_chamados.py
def page_tickets_list(driver, wait):
    driver.get(URL_SUAP + "centralservicos/listar_chamados_suporte/")
    wait.until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div.general-box"))
    )

# op_importar.py
def page_ticket_details(driver, wait, ticket_id):
    driver.get(URL_SUAP + "centralservicos/chamado/" + ticket_id)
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

# op_ocupacao.py
def page_report_attendants(driver, wait):
    driver.get(URL_SUAP + "/centralservicos/relatorio_atendentes/"
                          "?grupo_atendimento=30&uo=&atendentes_form=Aguarde..."
    )
    wait.until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div.card h4"))
    )
