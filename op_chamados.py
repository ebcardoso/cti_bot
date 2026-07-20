import lib_chrome
import lib_logs
from datetime import datetime
from lib_date import should_send_ticket
from selenium.webdriver.common.by import By
from bs4 import BeautifulSoup

def op_chamados(bot, chat_id_list, env_vars):
    print(datetime.now().strftime("%Y-%m-%d_%H:%M:%S")+" -----Iniciando Verificacao de Chamados")

    # Instância do navegador
    try:
        driver = lib_chrome.start_driver()
    except Exception as e:
        lib_logs.save_error_log(str(e))
        print(datetime.now().strftime("%Y-%m-%d_%H:%M:%S")+" -----Falha ao Realizar Verificacao")
        return

    try:
        # Instância do navegador
        driver.get("https://suap.ifrn.edu.br/accounts/login/")

        # Preenche os campos do login
        driver.find_element(By.NAME, "username").send_keys(env_vars["username"])
        driver.find_element(By.NAME, "password").send_keys(env_vars["password"])

        # Clica no botão de login
        btn = driver.find_element(By.CLASS_NAME, "success")
        btn.click()

        # Acessa a área de chamados
        driver.get("https://suap.ifrn.edu.br/centralservicos/listar_chamados_suporte/")

        # Obtendo o html da página
        html = driver.page_source
        soup = BeautifulSoup(html, 'html.parser')

        # Obtendo os cards dos chamados
        tickets_scrap = soup.find_all('div', class_='general-box')

        # Separando os dados dos cards dos chamados
        tickets_list = []
        for ts in tickets_scrap:
            ticket = []
            ticket.append("https://suap.ifrn.edu.br"+ts.find('a').get('href'))
            ticket.append(ts.find('strong').get_text())
            ticket.append(ts.find('p').get_text())

            for ticket_data in ts.find_all('div', class_='list-item'):
                ticket.append(ticket_data.find('dd').get_text())

            # Checagem da Data
            if (should_send_ticket(ticket[4])):
                tickets_list.append({
                    "link": ticket[0],
                    "type": ticket[1],
                    "description": ticket[2],
                    "opener": ticket[3],
                    "opening_date": ticket[4],
                    "sla": ticket[5]
                })

        for ticket in tickets_list:
            for chat_id in chat_id_list:
                bot.send_message(chat_id, "⚠️NOVO CHAMADO⚠️"+"\n\n- Tipo: "+ticket["type"]+".\n- Descrição: "+ticket["description"]+"\n\n- Interessado: "+ticket["opener"]+"\n- Data de Abertura: "+ticket["opening_date"]+"\n\n"+ticket["link"])

        # Imprimindo Log
        print(datetime.now().strftime("%Y-%m-%d_%H:%M:%S")+" ---Chamados Analisados: "+str(len(tickets_scrap)))
        print(datetime.now().strftime("%Y-%m-%d_%H:%M:%S")+" ---Chamados Enviados: "+str(len(tickets_list)))

        print(datetime.now().strftime("%Y-%m-%d_%H:%M:%S")+" -----Verificação Concluída")
    except Exception as e:
        lib_logs.save_error_log(str(e))
        print(datetime.now().strftime("%Y-%m-%d_%H:%M:%S")+" -----Falha ao Realizar Verificacao")
    finally:
        driver.quit()
