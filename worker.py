import os
import sys
import argparse
from playwright.sync_api import sync_playwright
from dotenv import load_dotenv

# Esta linha agora garante que o .env sempre tenha prioridade
load_dotenv(override=True)

def executar_download_completo(taxon_code, media_type):
    try:
        with sync_playwright() as p:
            username = os.getenv("EBIRD_USER")
            password = os.getenv("EBIRD_PASS")
            if not username or not password:
                raise ValueError("Credenciais EBIRD_USER ou EBIRD_PASS não encontradas no ambiente")

            browser = p.chromium.launch(headless=True, channel="chrome")
            context = browser.new_context(
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36',
                accept_downloads=True
            )
            page = context.new_page()

            page.goto("https://secure.birds.cornell.edu/cassso/login", timeout=60000)
            
            page.wait_for_selector("#input-user-name", timeout=60000)
            page.fill("#input-user-name", username)
            page.fill("#input-password", password)
            page.click("#form-submit")
            page.locator("#form-submit").wait_for(state="detached", timeout=60000)
            
            url = f"https://search.macaulaylibrary.org/catalog?mediaType={media_type}&taxonCode={taxon_code}"
            page.goto(url, timeout=60000)

            export_button = page.get_by_role("button", name="Export")
            export_button.wait_for(state="visible", timeout=30000)

            with page.expect_download(timeout=30000) as download_info:
                export_button.click()
            
            download = download_info.value
            
            pasta_download = "downloads_csv"
            if not os.path.exists(pasta_download):
                os.makedirs(pasta_download)
            
            caminho_arquivo = os.path.join(pasta_download, f"{taxon_code}_{media_type}.csv")
            download.save_as(caminho_arquivo)
            
            browser.close()
            return caminho_arquivo
    except Exception as e:
        print(f"ERRO no worker Python: {e}", file=sys.stderr)
        return None

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("taxon_code", help="O código do táxon para a busca.")
    parser.add_argument("media_type", help="O tipo de mídia (audio, photo, video).")
    args = parser.parse_args()
    
    caminho_final = executar_download_completo(args.taxon_code, args.media_type)
    
    if caminho_final:
        print(caminho_final)