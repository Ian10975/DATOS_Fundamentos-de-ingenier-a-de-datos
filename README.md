# Proyecto de Web Scraping y Análisis de Noticias



### Fuente de Datos Seleccionada: El Universal (México)

**¿Por qué El Universal?**
- **Relevancia:** Uno de los periódicos más importantes de México
- **Actualización constante:** Noticias frescas y actualizadas regularmente
- **Estructura HTML consistente:** Facilita la extracción automatizada
- **Accesibilidad:** Menos medidas anti-scraping agresivas comparado con otros sitios

### Flujo de Adquisición de Datos

```mermaid
graph TD
    A[Web Scraping] --> B[Extracción de Datos]
    B --> C[Validación y Limpieza]
    C --> D[Serialización JSONL]
    D --> E[Perfilado de Calidad]
    E --> F[Validación contra Contrato]
    F --> G[Almacenamiento Final]
```

##  Instalación y Uso

### Prerrequisitos

```bash
pip install -r requirements.txt
```

### Ejecución del Pipeline Completo

#### Opción 1: Usando Jupyter Notebook (Recomendado)
```bash
jupyter notebook notebooks/tareas/NB1.4\ Web\ Scraping\ y\ Análisis\ de\ Noticias.ipynb
```

#### Opción 2: Scripts individuales
1. **Extracción de Noticias:**
```bash
python src/scraper.py
```

2. **Análisis de Calidad:**
```bash
python src/data_profiling.py
```

### Archivos Generados

- `data/raw/noticias.jsonl` - Datos extraídos en formato JSONL
- `reports/perfilado.md` - Reporte de calidad de datos
- `contracts/schema.yaml` - Contrato de datos
- `notebooks/tareas/NB1.4 Web Scraping y Análisis de Noticias.ipynb` - Tutorial interactivo

##  Estructura de Datos

Cada noticia extraída contiene los siguientes campos:

```json
{
  "id": "e3092c63a76d",
  "titulo": "Título de la noticia",
  "fecha": "2025-10-02",
  "url": "https://www.eluniversal.com.mx/...",
  "fuente": "El Universal",
  "autor": "Nombre del Autor",
  "capturado_ts": "2025-10-02T17:16:28.898155+00:00"
}
```

## 🔍 Implementación Técnica

### Web Scraper (`src/scraper.py`)

**Características principales:**
- **Selectores CSS robustos:** Múltiples estrategias de extracción
- **Rate limiting:** Pausas entre requests para ser respetuoso
- **Manejo de errores:** Recuperación graceful ante fallos
- **User-Agent rotation:** Evita detección como bot
- **Extracción inteligente de fechas:** Parsing de múltiples formatos

**Selectores utilizados:**
```python
article_selectors = [
    'a[href*="/noticias/"]',
    'a[href*="/articulo/"]', 
    'a[href*="/nota/"]',
    'h2 a', 'h3 a'
]
```

### Problemas Encontrados y Soluciones

1. **URL de "últimas noticias" no disponible**
   - **Solución:** Cambio a página principal con selectores más amplios

2. **Títulos excesivamente largos**
   - **Problema:** Algunos títulos incluían contenido adicional
   - **Solución:** Implementación de límites de longitud y limpieza

3. **Baja cobertura de autores (15%)**
   - **Problema:** Muchos artículos no muestran autor claramente
   - **Solución:** Múltiples selectores CSS y manejo de valores nulos

4. **Timeouts en sitios externos**
   - **Solución:** Timeouts configurables y manejo de excepciones

## Calidad de Datos

### Métricas Actuales
- **Total de registros:** 20
- **URLs válidas:** 100%
- **Fechas válidas:** 100%
- **Duplicados:** 0
- **Cobertura de autores:** 15%

### Recomendaciones de Mejora
- Mejorar selectores para extracción de autores
- Implementar limpieza adicional de títulos largos
- Añadir validación de contenido duplicado por similitud

## Contrato de Datos

El proyecto incluye un contrato de datos completo (`contracts/schema.yaml`) que define:

- **Esquema de campos:** Tipos, formatos y restricciones
- **Reglas de calidad:** Completitud, unicidad, validez
- **SLAs:** Disponibilidad, frescura, precisión
- **Governance:** Clasificación, retención, compliance
- **Monitoreo:** Alertas y umbrales de calidad

## Organización del Proyecto

```
fundamentosdatosconda/
├── notebooks/
│   ├── tutoriales/             # Tutoriales del curso
│   │   ├── NB1.1 Análisis de Datos con Python.ipynb
│   │   ├── NB1.2 Consultas SQL con Python.ipynb
│   │   └── NB1.3 ¿Cómo funcionan las APIs.ipynb
│   └── tareas/                 #  Tareas y ejercicios
│       └── NB1.4 Web Scraping y Análisis de Noticias.ipynb
├── src/
│   ├── scraper.py              #  Web scraper principal
│   └── data_profiling.py       #  Análisis de calidad
├── data/raw/
│   └── noticias.jsonl          #  Datos extraídos
├── contracts/
│   └── schema.yaml             #  Contrato de datos
├── reports/
│   └── perfilado.md            # Reporte de calidad
└── requirements.txt            # Dependencias
```


--------
<p><small>Project based on the <a target="_blank" href="https://github.com/Chim-SO/cookiecutter-mlops/">cookiecutter MLOps project template</a>
that is originally based on <a target="_blank" href="https://drivendata.github.io/cookiecutter-data-science/">cookiecutter data science project template</a>. 
#cookiecuttermlops #cookiecutterdatascience</small></p>
