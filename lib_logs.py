from datetime import datetime
from pathlib import Path

def print_log(log):
    print(datetime.now().strftime("%Y-%m-%d_%H:%M:%S")+" "+log)

def save_error_log(error_log):
    # Criando o título do arquivo
    file_title = datetime.now().strftime("%Y-%m-%d_%H:%M:%S.%f"+"_error")

    # Setando o local do arquivo e salvando o log
    file_path = Path(f"logs/{file_title}.txt")
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(error_log)
