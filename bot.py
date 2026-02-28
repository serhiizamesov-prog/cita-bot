import os
import time
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

URL = "https://icp.administracionelectronica.gob.es/icpplus/index.html"

TOKEN = os.environ.get("TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

CHECK_INTERVAL = 300  # 5 минут


def send_telegram():
    message = (
        "🔥 CITA DISPONIBLE!\n"
        "Madrid - Conflicto Ucrania\n\n"
        "👉 https://icp.administracionelectronica.gob.es/icpplus/index.html"
    )

    requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data={"chat_id": CHAT_ID, "text": message}
    )


def check_cita():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(options=options)

    try:
        driver.get(URL)
        wait = WebDriverWait(driver, 20)

        Select(driver.find_element(By.ID, "form")).select_by_visible_text("Madrid")
        driver.find_element(By.ID, "btnAceptar").click()

        wait.until(EC.presence_of_element_located((By.NAME, "tramiteGrupo[0]")))
        select_tramite = Select(driver.find_element(By.NAME, "tramiteGrupo[0]"))

        for option in select_tramite.options:
            if "Ucrania" in option.text:
                select_tramite.select_by_visible_text(option.text)
                break

        driver.find_element(By.ID, "btnAceptar").click()

        time.sleep(5)

        if "No hay citas disponibles" not in driver.page_source:
            send_telegram()
            return True

    except Exception as e:
        print("Error:", e)

    finally:
        driver.quit()

    return False


while True:
    if check_cita():
        break
    time.sleep(CHECK_INTERVAL)
