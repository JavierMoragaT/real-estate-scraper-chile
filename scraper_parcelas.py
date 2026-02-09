import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random

# --- CONFIGURACIÓN ---
# URL de búsqueda: Parcelas en Región de los Ríos (Valdivia y alrededores)
# Puedes cambiar esta URL por la búsqueda exacta que tú quieras en el navegador
URL_OBJETIVO = "https://www.portalinmobiliario.com/venta/parcelas/los-rios"

# Cabeceras para "disfrazarnos" de navegador humano (Muy importante para no ser bloqueados)
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Accept-Language": "es-ES,es;q=0.9"
}

def obtener_datos_parcelas():
    print(f"📡 Conectando a: {URL_OBJETIVO}...")
    
    # 1. Hacemos la petición a la web
    response = requests.get(URL_OBJETIVO, headers=HEADERS)
    
    # ... después de response = requests.get(...)
    
    # GUARDA EL HTML PARA INSPECCIONARLO
    with open("debug_pagina.html", "w", encoding="utf-8") as f:
        f.write(response.text)
    print("ARCHIVO DEBUG GUARDADO. Ábrelo en tu navegador para ver qué bajó el script.")
    
    # Verificamos si nos dejaron entrar (Código 200 = Éxito)
    if response.status_code != 200:
        print(f"❌ Error al conectar: {response.status_code}")
        return []

    print("✅ Conexión exitosa. Extrayendo datos...")
    
    # 2. Convertimos el texto HTML en un objeto manipulable (La "Sopa")
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # 3. Buscamos las tarjetas de las propiedades
    # NOTA: Estas clases ('ui-search-layout__item') pueden cambiar. 
    # Si no encuentra nada, hay que inspeccionar el sitio web (F12) para actualizar esto.
    resultados = soup.find_all('li', class_='ui-search-layout__item')
    
    lista_parcelas = []

    for item in resultados:
        try:
            # --- 1. PRECIO ---
            # Buscamos el contenedor nuevo del precio
            precio_container = item.find('div', class_='poly-component__price')
            if precio_container:
                # A veces el precio está sucio, tomamos todo el texto
                precio = precio_container.text.strip().replace('CLP', '').replace('UF', '')
            else:
                precio = "0"
            
            # --- 2. TÍTULO Y LINK ---
            # En tu foto, el título es un tag <a> con clase 'poly-component__title'
            titulo_tag = item.find('a', class_='poly-component__title')
            
            if titulo_tag:
                titulo = titulo_tag.text.strip()
                link = titulo_tag['href'] # El link está en el mismo tag
            else:
                titulo = "Sin Título"
                link = ""
            
            # --- 3. UBICACIÓN ---
            # Exactamente como sale en tu captura
            ubicacion_tag = item.find('span', class_='poly-component__location')
            ubicacion = ubicacion_tag.text.strip() if ubicacion_tag else "Desconocida"
            
            # Guardamos
            parcela = {
                'Titulo': titulo,
                'Precio_Bruto': precio, # Lo guardamos como bruto por ahora
                'Ubicacion': ubicacion,
                'Link': link
            }
            lista_parcelas.append(parcela)
            
        except Exception as e:
            print(f"⚠️ Error en una propiedad: {e}")
            continue

    return lista_parcelas

# --- EJECUCIÓN PRINCIPAL ---
if __name__ == "__main__":
    datos = obtener_datos_parcelas()
    
    if datos:
        # 4. Transformación a DataFrame (Tabla)
        df = pd.DataFrame(datos)
        
        # Limpieza básica: Quitamos puntos del precio para poder calcular después
        df['Precio_UF'] = df['Precio_UF'].str.replace('.', '', regex=False)
        
        print(f"\n📊 Se encontraron {len(df)} parcelas.")
        print(df.head()) # Muestra las primeras 5
        
        # 5. Guardado (Carga)
        nombre_archivo = "parcelas_sur_chile.csv"
        df.to_csv(nombre_archivo, index=False, encoding='utf-8-sig') # utf-8-sig es para que Excel lea bien las tildes
        print(f"\n💾 Archivo guardado exitosamente: {nombre_archivo}")
    else:
        print("No se encontraron datos. Revisa los selectores HTML.")