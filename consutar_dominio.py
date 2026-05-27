from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import quote
import time

def buscar_solucoes_dominio(termos):
    # 1. Configurando o navegador para rodar em modo invisível (Headless)
    options = webdriver.ChromeOptions()
    options.add_argument('--headless')
    options.add_argument('--disable-gpu')
    options.add_argument('--no-sandbox')
    
    # Inicializa o WebDriver (certifique-se de ter o chromedriver instalado ou use webdriver-manager)
    driver = webdriver.Chrome(options=options)
    
    resultados = {}

    try:
        for termo in termos:
            # Codifica o termo para o formato de URL (ex: "Folha de Pagamento" vira "Folha%20de%20Pagamento")
            termo_url = quote(termo)
            url_pesquisa = f"https://suporte.dominioatendimento.com/central/faces/central-solucoes-resultados.html?moduloSolucao=0&pagina=1&palavraChave={termo_url}&isClearModulo=true"
            
            driver.get(url_pesquisa)
            
            # 2. O Pulo do Gato: Esperar o JavaScript carregar a div #listagemSolucoes
            wait = WebDriverWait(driver, 15)
            
            try:
                # Espera até que pelo menos um item da lista apareça na tela
                wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "#listagemSolucoes a")))
            except Exception as e:
                resultados[termo] = [{"titulo": "Nenhum resultado encontrado ou erro de carregamento", "link": None}]
                continue
            
            # 3. Extraindo os dados da página renderizada
            elementos_a = driver.find_elements(By.CSS_SELECTOR, "#listagemSolucoes a")
            
            lista_opcoes = []
            
            # Pegando apenas as 5 opções mais relevantes (os primeiros resultados do site)
            for el in elementos_a[:5]:
                link = el.get_attribute('href')
                
                # Buscando o parágrafo que contém o título dentro da tag <a>
                try:
                    titulo_el = el.find_element(By.CSS_SELECTOR, "p.txt")
                    titulo = titulo_el.text.strip()
                except:
                    titulo = "Título não encontrado"
                
                if link:
                    lista_opcoes.append({
                        "titulo": titulo,
                        "link": link
                    })
            
            resultados[termo] = lista_opcoes
            time.sleep(1) # Uma pequena pausa para não sobrecarregar o servidor deles

    finally:
        driver.quit() # Sempre feche o navegador no fim

    return resultados

# ==========================================
# TESTANDO A PSEUDO API
# ==========================================
if __name__ == "__main__":
    # O input de termos (pode vir de um terminal, de uma interface gráfica, de um arquivo...)
    termos_input = ["ICMS", "eSocial", "DIFAL"]
    
    print("Iniciando buscas na central de soluções...\n")
    opcoes_relevantes = buscar_solucoes_dominio(termos_input)
    
    # Jogando para a tela de forma estruturada
    for termo, opcoes in opcoes_relevantes.items():
        print(f"--- Melhores opções para: {termo.upper()} ---")
        for i, opcao in enumerate(opcoes, 1):
            print(f"{i}. {opcao['titulo']}")
            print(f"   Link: {opcao['link']}\n")