import time
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options

# CONFIGURACIÓN
URL_OBJETIVO = "https://www.portalinmobiliario.com/venta/parcelas/los-rios"

def iniciar_navegador():
    print("🚀 Iniciando navegador automatizado...")
    opts = Options()
    # opts.add_argument("--headless") # Si descomentas esto, el navegador no se ve (modo fantasma)
    opts.add_argument("--start-maximized") # Abrir pantalla completa
    # Esto ayuda a que no detecten que es un robot tan fácil
    opts.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    # Instala y lanza el driver de Chrome automáticamente
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=opts)
    return driver

def obtener_datos():
    driver = iniciar_navegador()
    
    try:
        print(f"📡 Navegando a: {URL_OBJETIVO}")
        driver.get(URL_OBJETIVO)
        
        # --- EL TRUCO ---
        # Esperamos 10 segundos. 
        # Esto da tiempo a que el navegador resuelva el "Challenge" de JavaScript
        # y cargue las parcelas reales.
        print("⏳ Esperando que cargue el contenido y pase el bloqueo...")
        time.sleep(10) 
        
        # Ahora que la página cargó, le pedimos el HTML ya procesado
        html_procesado = driver.page_source
        soup = BeautifulSoup(html_procesado, 'html.parser')
        
        # --- EXTRACCIÓN (Usando las clases de tu foto) ---
        lista_parcelas = []
        
        # Buscamos las tarjetas usando la clase contenedora que vimos en tu foto
        resultados = soup.find_all('li', class_='ui-search-layout__item')
        
        print(f"🔍 Se encontraron {len(resultados)} tarjetas.")
        
        for item in resultados:
            try:
                # 1. PRECIO (Buscamos dentro del contenedor poly-component__price)
                precio_div = item.find('div', class_='poly-component__price')
                if precio_div:
                    precio = precio_div.text.strip().replace('CLP', '').replace('UF', '')
                else:
                    # Intento secundario por si usa formato antiguo
                    precio_span = item.find('span', class_='andes-money-amount__fraction')
                    precio = precio_span.text.strip() if precio_span else "0"

                # 2. TÍTULO Y LINK
                # En tu foto el título es un tag <a> con clase 'poly-component__title'
                titulo_tag = item.find('a', class_='poly-component__title')
                if titulo_tag:
                    titulo = titulo_tag.text.strip()
                    link = titulo_tag['href']
                else:
                    titulo = "Sin Título"
                    link = ""

                # 3. UBICACIÓN
                ubicacion_tag = item.find('span', class_='poly-component__location')
                ubicacion = ubicacion_tag.text.strip() if ubicacion_tag else "Desconocida"

                parcela = {
                    'Titulo': titulo,
                    'Precio': precio,
                    'Ubicacion': ubicacion,
                    'Link': link
                }
                lista_parcelas.append(parcela)
                
            except Exception as e:
                print(f"Error extrayendo item: {e}")
                continue
                
        return lista_parcelas

    finally:
        # Cerramos el navegador al terminar (importante para no llenar la RAM)
        print("🛑 Cerrando navegador...")
        driver.quit()

if __name__ == "__main__":
    datos = obtener_datos()
    
    if datos:
        df = pd.DataFrame(datos)
        print("\n📊 DATOS EXTRAÍDOS:")
        print(df[['Titulo', 'Precio', 'Ubicacion']].head())
        
        df.to_csv("parcelas_selenium.csv", index=False, encoding='utf-8-sig')
        print("\n✅ ÉXITO: Archivo 'parcelas_selenium.csv' guardado.")
    else:
        print("\n❌ No se extrajeron datos. Revisa si la página cargó bien.")