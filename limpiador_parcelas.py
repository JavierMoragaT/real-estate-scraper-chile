import pandas as pd

# CONFIGURACIÓN
VALOR_UF_HOY = 39682  # Puedes actualizar esto o sacarlo de una API después
ARCHIVO_ENTRADA = "parcelas_selenium.csv"
ARCHIVO_SALIDA = "parcelas_limpias_final.csv"

def limpiar_precio(texto_precio):
    """
    Convierte textos sucios como 'UF 1.200' o '$ 50.000.000' a números enteros en Pesos.
    """
    if pd.isna(texto_precio):
        return 0
    
    # Convertimos a string por si acaso
    texto = str(texto_precio).upper().strip()
    
    # Caso 1: Precio en UF
    if "UF" in texto:
        # Quitamos letras y puntos, dejamos solo números y comas decimales
        limpio = texto.replace("UF", "").replace(".", "").replace(",", ".").strip()
        try:
            valor_uf = float(limpio)
            return int(valor_uf * VALOR_UF_HOY) # Convertimos a pesos
        except:
            return 0
            
    # Caso 2: Precio en Pesos ($)
    elif "$" in texto or "CLP" in texto:
        limpio = texto.replace("$", "").replace("CLP", "").replace(".", "").strip()
        try:
            return int(limpio)
        except:
            return 0
    
    # Caso 3: Solo número (Asumimos UF por defecto en parcelas, o 0 si es sospechoso)
    else:
        # Aquí puedes decidir. A veces ponen "1200" y son UF.
        try:
            # Quitamos puntos de mil
            limpio = texto.replace(".", "")
            valor = float(limpio)
            # Regla heurística: Si es menor a 100.000, probablemente es UF.
            if valor < 100000:
                return int(valor * VALOR_UF_HOY)
            else:
                return int(valor)
        except:
            return 0

def procesar_datos():
    print("🧹 Iniciando limpieza de datos...")
    
    # 1. Cargar el CSV sucio
    try:
        df = pd.read_csv(ARCHIVO_ENTRADA)
    except FileNotFoundError:
        print(f"❌ No encuentro el archivo {ARCHIVO_ENTRADA}. Asegúrate de haber corrido el scraper primero.")
        return

    # 2. Aplicar la limpieza de precios
    # Creamos una columna nueva 'Precio_CLP' aplicando la función a cada fila
    df['Precio_CLP'] = df['Precio'].apply(limpiar_precio)
    
    # 3. Filtros de Calidad
    # Eliminamos las que tengan precio 0 (normalmente son "Precio a consultar")
    df_limpio = df[df['Precio_CLP'] > 0].copy()
    
    # Creamos una columna legible de precio en millones (ej: 45.6 M)
    df_limpio['Precio_Millones'] = df_limpio['Precio_CLP'] / 1000000
    df_limpio['Precio_Millones'] = df_limpio['Precio_Millones'].round(1)
    
    # 4. Ordenar: Las más baratas primero
    df_limpio = df_limpio.sort_values(by='Precio_CLP', ascending=True)
    
    # 5. Guardar
    df_limpio.to_csv(ARCHIVO_SALIDA, index=False, encoding='utf-8-sig')
    
    print(f"✨ ¡Listo! De {len(df)} parcelas originales, quedaron {len(df_limpio)} con precio válido.")
    print(f"💾 Guardado en: {ARCHIVO_SALIDA}")
    
    # Mostrar el Top 5 más baratas en consola
    print("\n🏆 TOP 5 PARCELAS MÁS BARATAS EN LOS RÍOS:")
    print(df_limpio[['Titulo', 'Precio_Millones', 'Ubicacion']].head(5).to_string(index=False))

if __name__ == "__main__":
    procesar_datos()