# Reporte de Perfilado de Calidad de Datos

## Resumen Ejecutivo

Este reporte analiza la calidad de 20 registros de noticias extraídas mediante web scraping.

## 1. Estadísticas Básicas

- **Número total de registros:** 20
- **Campos disponibles:** id, titulo, fecha, url, fuente, autor, capturado_ts

## 2. Análisis de Valores Nulos

| Campo | Valores Nulos | Porcentaje |
|-------|---------------|------------|
| id | 0 | 0.0% |
| titulo | 0 | 0.0% |
| fecha | 0 | 0.0% |
| url | 0 | 0.0% |
| fuente | 0 | 0.0% |
| autor | 17 | 85.0% |
| capturado_ts | 0 | 0.0% |

## 3. Análisis de Duplicados

- **Duplicados por ID:** 0
- **Duplicados por URL:** 0
- **Duplicados por título:** 0

## 4. Consistencia de Formatos

### URLs
- **URLs válidas:** 20 (100.0%)
- **URLs inválidas:** 0

### Fechas
- **Fechas válidas (formato YYYY-MM-DD):** 20 (100.0%)
- **Fechas inválidas:** 0

### Timestamps de Captura
- **Timestamps válidos (formato ISO):** 20 (100.0%)
- **Timestamps inválidos:** 0

## 5. Análisis de Contenido

### Longitud de Títulos
- **Mínimo:** 17 caracteres
- **Máximo:** 231 caracteres
- **Promedio:** 69.1 caracteres
- **Mediana:** 64.0 caracteres

### Fuentes
- **El Universal:** 20 artículos

### Autores
- **Artículos con autor:** 3 (15.0%)
- **Autores únicos:** 3

## 6. Recomendaciones de Mejora

- **Mejorar extracción de autores:** Más del 50% de los artículos no tienen información de autor. Revisar selectores CSS para capturar esta información.
- **Revisar títulos largos:** Algunos títulos son excesivamente largos, posiblemente incluyendo contenido adicional no deseado.

---
*Reporte generado el 2025-10-02 11:17:53*
