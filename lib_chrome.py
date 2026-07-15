from selenium.webdriver.chrome.options import Options
from selenium import webdriver

def start_driver():
    # Settings options for chrome
    chrome_options = Options()
    chrome_options.add_argument("headless")
    chrome_options.add_argument("no-sandbox")
    chrome_options.add_argument("disable-dev-shm-usage")
    chrome_options.add_argument("disable-gpu")
    chrome_options.add_argument("disable-software-rasterizer")

    # Creating instance of driver
    driver = webdriver.Chrome(options=chrome_options)
    driver.set_page_load_timeout(30)
    # driver.implicitly_wait(10)

    return driver
