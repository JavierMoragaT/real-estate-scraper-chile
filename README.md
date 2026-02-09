# 🌲 Real Estate Market Intelligence Tool (Chile)

Proyecto de Ingeniería de Datos End-to-End que automatiza la búsqueda de oportunidades de inversión inmobiliaria en la Región de los Ríos.

## 🚀 Arquitectura
Este proyecto implementa un pipeline ETL completo:
1. **Extracción:** Bot automatizado con **Selenium** que navega sitios dinámicos (SPA) y maneja bloqueos de JavaScript/Captcha.
2. **Transformación:** Limpieza de datos con **Pandas** (Normalización de divisas UF/CLP, detección de outliers).
3. **Visualización:** Dashboard interactivo en **Streamlit** para filtrar oportunidades por precio y ubicación.

## 🛠️ Tecnologías
- Python 3.10+
- Selenium Webdriver (Headless Chrome)
- Pandas & NumPy
- Streamlit & Plotly
- Git Version Control

## 📊 Impacto
Reduce el tiempo de búsqueda manual de propiedades en un **90%**, centralizando datos dispersos y permitiendo alertas tempranas de precios bajos.
