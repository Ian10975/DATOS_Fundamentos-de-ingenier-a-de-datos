#!/usr/bin/env python3
"""
Script de perfilado de calidad de datos para noticias.jsonl
Analiza la calidad de los datos extraídos del scraping
"""

import pandas as pd
import json
import re
from urllib.parse import urlparse
from datetime import datetime
import os

def load_jsonl_data(filepath: str) -> pd.DataFrame:
    """Carga datos desde archivo JSONL"""
    data = []
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            data.append(json.loads(line.strip()))
    return pd.DataFrame(data)

def validate_url_format(url: str) -> bool:
    """Valida si una URL tiene formato correcto"""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False

def validate_date_format(date_str: str) -> bool:
    """Valida si una fecha tiene formato ISO (YYYY-MM-DD)"""
    if pd.isna(date_str) or date_str is None:
        return False
    
    try:
        # Intentar parsear como fecha ISO
        datetime.strptime(str(date_str), '%Y-%m-%d')
        return True
    except ValueError:
        return False

def validate_timestamp_format(ts_str: str) -> bool:
    """Valida si un timestamp tiene formato ISO correcto"""
    if pd.isna(ts_str) or ts_str is None:
        return False
    
    try:
        # Intentar parsear timestamp ISO
        datetime.fromisoformat(str(ts_str).replace('Z', '+00:00'))
        return True
    except ValueError:
        return False

def analyze_data_quality(df: pd.DataFrame) -> dict:
    """Realiza análisis completo de calidad de datos"""
    
    # Estadísticas básicas
    total_records = len(df)
    
    # Análisis de valores nulos
    null_analysis = {}
    for column in df.columns:
        null_count = df[column].isnull().sum()
        null_percentage = (null_count / total_records) * 100
        null_analysis[column] = {
            'count': null_count,
            'percentage': round(null_percentage, 2)
        }
    
    # Análisis de duplicados
    duplicates_by_id = df.duplicated(subset=['id']).sum()
    duplicates_by_url = df.duplicated(subset=['url']).sum()
    duplicates_by_title = df.duplicated(subset=['titulo']).sum()
    
    # Análisis de consistencia de formatos
    url_validation = df['url'].apply(validate_url_format)
    valid_urls = url_validation.sum()
    invalid_urls = total_records - valid_urls
    
    date_validation = df['fecha'].apply(validate_date_format)
    valid_dates = date_validation.sum()
    invalid_dates = total_records - valid_dates
    
    timestamp_validation = df['capturado_ts'].apply(validate_timestamp_format)
    valid_timestamps = timestamp_validation.sum()
    invalid_timestamps = total_records - valid_timestamps
    
    # Análisis de longitud de campos
    title_lengths = df['titulo'].str.len()
    
    # Análisis de fuentes
    sources = df['fuente'].value_counts()
    
    # Análisis de autores
    authors_with_data = df['autor'].notna().sum()
    unique_authors = df['autor'].nunique()
    
    return {
        'basic_stats': {
            'total_records': total_records,
            'columns': list(df.columns)
        },
        'null_analysis': null_analysis,
        'duplicates': {
            'by_id': duplicates_by_id,
            'by_url': duplicates_by_url,
            'by_title': duplicates_by_title
        },
        'format_consistency': {
            'urls': {
                'valid': valid_urls,
                'invalid': invalid_urls,
                'percentage_valid': round((valid_urls / total_records) * 100, 2)
            },
            'dates': {
                'valid': valid_dates,
                'invalid': invalid_dates,
                'percentage_valid': round((valid_dates / total_records) * 100, 2)
            },
            'timestamps': {
                'valid': valid_timestamps,
                'invalid': invalid_timestamps,
                'percentage_valid': round((valid_timestamps / total_records) * 100, 2)
            }
        },
        'content_analysis': {
            'title_lengths': {
                'min': title_lengths.min(),
                'max': title_lengths.max(),
                'mean': round(title_lengths.mean(), 2),
                'median': title_lengths.median()
            },
            'sources': sources.to_dict(),
            'authors': {
                'with_data': authors_with_data,
                'unique_count': unique_authors,
                'coverage_percentage': round((authors_with_data / total_records) * 100, 2)
            }
        }
    }

def generate_markdown_report(analysis: dict, output_path: str):
    """Genera reporte en formato Markdown"""
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# Reporte de Perfilado de Calidad de Datos\n\n")
        f.write("## Resumen Ejecutivo\n\n")
        f.write(f"Este reporte analiza la calidad de {analysis['basic_stats']['total_records']} registros de noticias extraídas mediante web scraping.\n\n")
        
        # Estadísticas básicas
        f.write("## 1. Estadísticas Básicas\n\n")
        f.write(f"- **Número total de registros:** {analysis['basic_stats']['total_records']}\n")
        f.write(f"- **Campos disponibles:** {', '.join(analysis['basic_stats']['columns'])}\n\n")
        
        # Análisis de valores nulos
        f.write("## 2. Análisis de Valores Nulos\n\n")
        f.write("| Campo | Valores Nulos | Porcentaje |\n")
        f.write("|-------|---------------|------------|\n")
        
        for field, stats in analysis['null_analysis'].items():
            f.write(f"| {field} | {stats['count']} | {stats['percentage']}% |\n")
        
        f.write("\n")
        
        # Análisis de duplicados
        f.write("## 3. Análisis de Duplicados\n\n")
        f.write(f"- **Duplicados por ID:** {analysis['duplicates']['by_id']}\n")
        f.write(f"- **Duplicados por URL:** {analysis['duplicates']['by_url']}\n")
        f.write(f"- **Duplicados por título:** {analysis['duplicates']['by_title']}\n\n")
        
        # Consistencia de formatos
        f.write("## 4. Consistencia de Formatos\n\n")
        
        f.write("### URLs\n")
        f.write(f"- **URLs válidas:** {analysis['format_consistency']['urls']['valid']} ({analysis['format_consistency']['urls']['percentage_valid']}%)\n")
        f.write(f"- **URLs inválidas:** {analysis['format_consistency']['urls']['invalid']}\n\n")
        
        f.write("### Fechas\n")
        f.write(f"- **Fechas válidas (formato YYYY-MM-DD):** {analysis['format_consistency']['dates']['valid']} ({analysis['format_consistency']['dates']['percentage_valid']}%)\n")
        f.write(f"- **Fechas inválidas:** {analysis['format_consistency']['dates']['invalid']}\n\n")
        
        f.write("### Timestamps de Captura\n")
        f.write(f"- **Timestamps válidos (formato ISO):** {analysis['format_consistency']['timestamps']['valid']} ({analysis['format_consistency']['timestamps']['percentage_valid']}%)\n")
        f.write(f"- **Timestamps inválidos:** {analysis['format_consistency']['timestamps']['invalid']}\n\n")
        
        # Análisis de contenido
        f.write("## 5. Análisis de Contenido\n\n")
        
        f.write("### Longitud de Títulos\n")
        f.write(f"- **Mínimo:** {analysis['content_analysis']['title_lengths']['min']} caracteres\n")
        f.write(f"- **Máximo:** {analysis['content_analysis']['title_lengths']['max']} caracteres\n")
        f.write(f"- **Promedio:** {analysis['content_analysis']['title_lengths']['mean']} caracteres\n")
        f.write(f"- **Mediana:** {analysis['content_analysis']['title_lengths']['median']} caracteres\n\n")
        
        f.write("### Fuentes\n")
        for source, count in analysis['content_analysis']['sources'].items():
            f.write(f"- **{source}:** {count} artículos\n")
        f.write("\n")
        
        f.write("### Autores\n")
        f.write(f"- **Artículos con autor:** {analysis['content_analysis']['authors']['with_data']} ({analysis['content_analysis']['authors']['coverage_percentage']}%)\n")
        f.write(f"- **Autores únicos:** {analysis['content_analysis']['authors']['unique_count']}\n\n")
        
        # Recomendaciones
        f.write("## 6. Recomendaciones de Mejora\n\n")
        
        # Generar recomendaciones basadas en el análisis
        recommendations = []
        
        if analysis['null_analysis']['autor']['percentage'] > 50:
            recommendations.append("- **Mejorar extracción de autores:** Más del 50% de los artículos no tienen información de autor. Revisar selectores CSS para capturar esta información.")
        
        if analysis['duplicates']['by_url'] > 0:
            recommendations.append(f"- **Eliminar duplicados:** Se encontraron {analysis['duplicates']['by_url']} URLs duplicadas que deben ser removidas.")
        
        if analysis['format_consistency']['dates']['percentage_valid'] < 90:
            recommendations.append("- **Mejorar formato de fechas:** Menos del 90% de las fechas tienen formato válido. Implementar mejor parsing de fechas.")
        
        if analysis['content_analysis']['title_lengths']['max'] > 200:
            recommendations.append("- **Revisar títulos largos:** Algunos títulos son excesivamente largos, posiblemente incluyendo contenido adicional no deseado.")
        
        if not recommendations:
            recommendations.append("- **Calidad general buena:** Los datos muestran buena calidad general con pocos problemas identificados.")
        
        for rec in recommendations:
            f.write(f"{rec}\n")
        
        f.write(f"\n---\n*Reporte generado el {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n")

def main():
    """Función principal"""
    input_file = 'data/raw/noticias.jsonl'
    output_file = 'reports/perfilado.md'
    
    print(" Iniciando análisis de calidad de datos...")
    
    # Cargar datos
    df = load_jsonl_data(input_file)
    print(f" Cargados {len(df)} registros")
    
    # Realizar análisis
    analysis = analyze_data_quality(df)
    print(" Análisis completado")
    
    # Generar reporte
    generate_markdown_report(analysis, output_file)
    print(f" Reporte generado: {output_file}")
    
    # Mostrar resumen en consola
    print("\n" + "="*50)
    print("RESUMEN DE CALIDAD DE DATOS")
    print("="*50)
    print(f"Total de registros: {analysis['basic_stats']['total_records']}")
    print(f"Duplicados por URL: {analysis['duplicates']['by_url']}")
    print(f"URLs válidas: {analysis['format_consistency']['urls']['percentage_valid']}%")
    print(f"Fechas válidas: {analysis['format_consistency']['dates']['percentage_valid']}%")
    print(f"Cobertura de autores: {analysis['content_analysis']['authors']['coverage_percentage']}%")

if __name__ == "__main__":
    main()

