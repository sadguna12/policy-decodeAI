from playwright.sync_api import sync_playwright
import time

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto('http://localhost:8501')
    time.sleep(3)
    
    html = page.evaluate('''(function() {
        var el = document.querySelector('[data-baseweb="tab-list"]');
        return el ? el.innerHTML : "Not found";
    })()''')
    print(html)
    browser.close()
