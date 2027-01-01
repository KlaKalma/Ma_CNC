"""Images de la vue coloree : une planche empilee, une planche eclatee."""
from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome"); pg=b.new_page(viewport={"width":1500,"height":1300},device_scale_factor=2)
    pg.goto("http://127.0.0.1:8123/index.html"); pg.wait_for_selector("#comp"); 
    pg.add_style_tag(content="main{max-width:1500px;padding:18px 24px}#couches,#plus,#moins,#f-tout,.info,.bas,main>p{display:none!important}.duo{display:block!important}#fonctions button{border-color:transparent;min-height:34px;font-size:17px}h1{font-size:34px}")
    for v,t,o in(("pile","Carte du pendant v1.6 : les 4 couches empilées","carte_couleurs.png"),("ecl","Carte du pendant v1.6 : les 4 couches séparées","carte_4_couches.png")):
        pg.evaluate("([v,t])=>{document.getElementById('v-'+v).click();document.querySelector('h1').textContent=t}",[v,t]); pg.wait_for_timeout(1000); pg.locator("main").screenshot(path="out/pendant_cnc_pcb/"+o)
