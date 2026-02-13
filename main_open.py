import pandas as pd
from selenium import webdriver
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os
import re

# --- CONFIGURATION ---
# Replace with your ServiceNow instance URL and Item ID
URL_CHAMADO = "https://YOUR_INSTANCE.service-now.com/snow?id=sc_cat_item&sys_id=YOUR_ITEM_ID"
DEBUG_PORT = "127.0.0.1:9222"
EXCEL_FILE = "tickets_data.xlsx"

def connect_edge():
    print("🚀 Connecting to EDGE (Debug Mode)...")
    options = EdgeOptions()
    options.add_experimental_option("debuggerAddress", DEBUG_PORT)
    try:
        return webdriver.Edge(options=options)
    except Exception as e:
        print(f"\n❌ CONNECTION ERROR: {e}")
        exit()

def surgical_fill_requester(driver, wait, value):
    print(f"   > Requester: '{value}'...")
    try:
        # Strategy: Search by Text Label to avoid dynamic ID issues
        xpath_trigger = "//span[contains(text(),'Solicitante')]/ancestor::div[contains(@class,'form-group')]//a[contains(@class,'select2-choice')]"
        
        trigger = wait.until(EC.element_to_be_clickable((By.XPATH, xpath_trigger)))
        trigger.click()
        
        search_box = wait.until(EC.visibility_of_element_located((By.XPATH, "//div[@id='select2-drop']//input")))
        search_box.clear()
        search_box.send_keys(value)
        
        time.sleep(4) 
        search_box.send_keys(Keys.TAB)
        time.sleep(1)
        return True
    except Exception as e:
        print(f"   ⚠️ Requester Error: {e}")
        return False

def fill_common_field(driver, wait, field_name, value):
    try:
        print(f"   > {field_name}: '{value}'...")
        xpath_trigger = f"//span[contains(text(),'{field_name}')]/ancestor::div[contains(@class,'form-group')]//a[contains(@class,'select2-choice')]"
        trigger = wait.until(EC.element_to_be_clickable((By.XPATH, xpath_trigger)))
        trigger.click()
        
        search_box = wait.until(EC.visibility_of_element_located((By.XPATH, "//div[@id='select2-drop']//input")))
        search_box.clear()
        search_box.send_keys(value)
        time.sleep(2.5) 
        search_box.send_keys(Keys.TAB)
        time.sleep(1)
        return True
    except Exception as e:
        print(f"   ⚠️ Error in '{field_name}': {e}")
        return False

def capture_ticket_number(driver):
    try:
        page_content = driver.find_element(By.TAG_NAME, "body").text
        match = re.search(r"(INC[0-9]+)", page_content)
        if match:
            return match.group(1)
        return None
    except:
        return None

def ensure_correct_page(driver):
    if "sc_cat_item" not in driver.current_url:
        print("   ⚠️ Incorrect URL. Redirecting...")
        driver.get(URL_CHAMADO)
        time.sleep(8) 
    else:
        driver.refresh()
        time.sleep(4)

def run_bot():
    if not os.path.exists(EXCEL_FILE):
        print(f"❌ Excel file not found: {EXCEL_FILE}")
        return

    df = pd.read_excel(EXCEL_FILE, dtype=str)
    driver = connect_edge()
    wait = WebDriverWait(driver, 20)

    print(f"\n📂 Data loaded! {len(df)} rows.")

    for index, row in df.iterrows():
        current_status = str(row.get('Status', '')).lower()
        if 'open' in current_status or 'success' in current_status: 
            continue
        
        requester = str(row['Solicitante'])
        description = str(row['Descricao'])
        
        print(f"\n🔄 Processing: {requester}")

        try:
            ensure_correct_page(driver)
            wait.until(EC.presence_of_element_located((By.ID, "sp_formfield_u_contact_phone")))
            time.sleep(1) 

            if not surgical_fill_requester(driver, wait, requester):
                 raise Exception("Critical Failure: Requester")

            # Custom fields filling logic here...
            # (Adatp based on your specific form fields)

            fill_common_field(driver, wait, "Selecione o local", "*Pass")
            fill_common_field(driver, wait, "Informe o setor", "*Adm")

            try:
                desc = wait.until(EC.visibility_of_element_located((By.ID, "sp_formfield_comments")))
                desc.clear()
                desc.send_keys(description)
            except: pass

            print("   > 🚀 Submitting...")
            time.sleep(2) 
            
            # JS Click to bypass overlays
            btn = driver.find_element(By.XPATH, "//button[contains(text(),'Submeter')]")
            driver.execute_script("arguments[0].scrollIntoView(true);", btn)
            time.sleep(1)
            driver.execute_script("arguments[0].click();", btn)

            print("   > Waiting confirmation...")
            time.sleep(10)
            
            ticket = capture_ticket_number(driver)
            
            if ticket:
                print(f"   ✅ SUCCESS! Ticket: {ticket}")
                df.at[index, 'Ticket_Result'] = ticket
                df.at[index, 'Status'] = 'Success'
            else:
                print(f"   ⚠️ Ticket submitted but number not captured.")

        except Exception as e:
            print(f"   ❌ FAILED: {e}")
            df.at[index, 'Status'] = 'Error'
        
        df.to_excel(EXCEL_FILE, index=False)

    print("\n🏁 Finished!")

if __name__ == "__main__":
    run_bot()