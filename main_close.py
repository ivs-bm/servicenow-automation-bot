import pandas as pd
from selenium import webdriver
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os

# --- CONFIGURATION ---
URL_BASE_FORM = "https://YOUR_INSTANCE.service-now.com/incident.do?sysparm_view_forced=true&sysparm_view=Fechamento&sysparm_query=number="
DEBUG_PORT = "127.0.0.1:9222"
DEFAULT_USER = "your.username"
EXCEL_FILE = "tickets_data.xlsx"

def connect_edge():
    print("🚀 Connecting to EDGE...")
    options = EdgeOptions()
    options.add_experimental_option("debuggerAddress", DEBUG_PORT)
    try:
        return webdriver.Edge(options=options)
    except Exception as e:
        print(f"\n❌ CONNECTION ERROR: {e}")
        exit()

def pierce_shadow_dom(driver):
    # Recursive script to find the main iframe inside Shadow DOMs
    script_find = """
    function findGsftMain(root) {
        var frames = root.querySelectorAll('iframe');
        for(var i=0; i<frames.length; i++) {
            if(frames[i].id === 'gsft_main' || frames[i].name === 'gsft_main') {
                return frames[i];
            }
        }
        var els = root.querySelectorAll('*');
        for(var i=0; i<els.length; i++) {
            if(els[i].shadowRoot) {
                var found = findGsftMain(els[i].shadowRoot);
                if(found) return found;
            }
        }
        return null;
    }
    return findGsftMain(document);
    """
    for _ in range(5):
        try:
            iframe = driver.execute_script(script_find)
            if iframe:
                driver.switch_to.frame(iframe)
                return True
        except:
            try: driver.switch_to.default_content()
            except: pass
        time.sleep(2)
    return False

def apply_template_and_save(driver, analyst_name):
    search_term = analyst_name.strip().lower()
    
    # Dynamic Template Search Script
    script_template = f"""
    try {{
        var btn = document.querySelector("button[data-type='template-list-overflow-button']") || document.querySelector("button.icon-ellipsis");
        if(btn) btn.click();
        
        setTimeout(function() {{
            var container = document.getElementById('templates-list-items');
            if (container) {{
                var links = container.getElementsByTagName('a');
                var term = '{search_term}';
                for (var i = 0; i < links.length; i++) {{
                    var txt = links[i].innerText.toLowerCase();
                    // Criteria: Analyst Name AND 'Closing' keyword
                    if (txt.indexOf(term) > -1 && txt.indexOf('fechamento') > -1) {{
                        links[i].click();
                        return;
                    }}
                }}
            }}
        }}, 2000);
        return 'OK';
    }} catch(e) {{ return 'ERRO'; }}
    """
    driver.execute_script(script_template)
    time.sleep(5) 

    script_save = """
    var btn = document.getElementById('sysverb_update');
    if (btn) {
        if (typeof gsftSubmit === 'function') { gsftSubmit(btn); return 'SALVO_GSFT'; }
        btn.click(); return 'SALVO_CLICK';
    }
    return 'ERRO_BOTAO';
    """
    res = driver.execute_script(script_save)
    return "SALVO" in str(res)

def process_ticket_retry(driver, inc, analyst):
    MAX_RETRIES = 3
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            driver.switch_to.default_content()
            driver.get(f"{URL_BASE_FORM}{inc}")
            time.sleep(8)
            
            if "incident" not in driver.current_url and "service-now" not in driver.current_url:
                raise Exception("Invalid URL.")

            if pierce_shadow_dom(driver):
                if apply_template_and_save(driver, analyst):
                    time.sleep(3) 
                    return True 
            else:
                print(f"      ⚠️ Attempt {attempt}: Shadow DOM not found.")

        except Exception as e:
            print(f"      ⚠️ Attempt {attempt} error: {e}")
            try: 
                driver.refresh()
                time.sleep(5)
            except: pass
            
    return False

def run_bot():
    if not os.path.exists(EXCEL_FILE):
        print(f"❌ File not found: {EXCEL_FILE}")
        return

    df = pd.read_excel(EXCEL_FILE, dtype=str)
    driver = connect_edge()
    
    pending = df[ (df['Ticket_Result'].str.startswith('INC', na=False)) & (df['Status'].str.lower() != 'closed') ]
    total = len(pending)
    
    print(f"\n📂 Starting Batch Closing: {total} tickets.")

    count = 0
    for index, row in df.iterrows():
        status = str(row.get('Status', '')).lower()
        inc = str(row.get('Ticket_Result', ''))
        
        raw_analyst = str(row.get('Analista', ''))
        analyst = DEFAULT_USER if (raw_analyst == 'nan' or raw_analyst.strip() == '') else raw_analyst

        if status == 'closed' or not inc.startswith('INC'):
            continue

        count += 1
        print(f"🔄 [{count}/{total}] {inc} (User: {analyst})...")

        success = process_ticket_retry(driver, inc, analyst)
        
        if success:
            print(f"✅ CLOSED!")
            df.at[index, 'Status'] = 'Closed'
        else:
            print(f"❌ FAILED.")
        
        df.to_excel(EXCEL_FILE, index=False)

    print("\n🏁 Finished!")

if __name__ == "__main__":
    run_bot()