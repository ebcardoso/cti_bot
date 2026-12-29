import lib_chrome
import lib_logs
from lib_date import should_send_ticket
from selenium.webdriver.common.by import By
from bs4 import BeautifulSoup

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

            ticket_id = ticket[0].split("/")[-2]

            tickets_list.append({
                "link": ticket[0],
                "subject": ticket[1],
                "description": ticket[2],
                "opener": ticket[3],
                "opening_date": ticket[4],
                "sla": ticket[5],
                "ticket_id": ticket_id,
            })

        # Armazenando no buffer
        for ticket in tickets_list:
            # Verifica se o chamado foi aberto dentro do range do buffer
            # E verifica se o chamado já foi salvo no buffer
            if (should_send_ticket(ticket["opening_date"], env_vars["seconds_to_buffer"])):
                if sql_connection.ticket_exists(ticket["ticket_id"]) is False:
                    sql_connection.save_ticket(ticket)

        # Busca os tickets que ainda não foram enviados
        tickets_not_sent = sql_connection.get_tickets_not_sent()

        # Envia os tickets aos usuários cadastrados e marca como enviado no Banco de Dados
        for ticket in tickets_not_sent:
            for chat_id in chat_id_list:
                bot.send_message(chat_id, "⚠️NOVO CHAMADO⚠️"+"\n\n- Tipo: "+ticket["subject"]+".\n- Descrição: "+ticket["description"]+"\n\n- Interessado: "+ticket["opener"]+"\n- Data de Abertura: "+ticket["opening_date"]+"\n\n"+ticket["link"])
                sql_connection.set_ticket_as_sent(ticket["ticket_id"])

        # Imprimindo Log
        lib_logs.print_log("---Chamados Analisados: "+str(len(tickets_scrap)))
        lib_logs.print_log("---Chamados Enviados: "+str(len(tickets_not_sent)))

        lib_logs.print_log("-----Verificação Concluída")
    except Exception as e:
        lib_logs.save_error_log(str(e))
        lib_logs.print_log("-----Falha ao Realizar Verificação")
    finally:
        driver.quit()
