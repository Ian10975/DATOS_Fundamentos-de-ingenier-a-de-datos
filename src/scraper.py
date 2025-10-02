#!/usr/bin/env python3
"""
Scraper de noticias para El Universal (México)
Extrae noticias recientes y las serializa en formato JSONL
"""

import requests
from bs4 import BeautifulSoup
import json
import hashlib
import datetime
from urllib.parse import urljoin, urlparse
import time
import logging
from typing import List, Dict, Optional
import os
import re

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ElUniversalScraper:
    """Scraper para extraer noticias de El Universal (México)"""
    
    def __init__(self):
        self.base_url = "https://www.eluniversal.com.mx"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        
    def generate_id(self, url: str, title: str) -> str:
        """Genera un ID único basado en URL y título"""
        content = f"{url}_{title}"
        return hashlib.md5(content.encode('utf-8')).hexdigest()[:12]
    
    def extract_date_from_text(self, text: str) -> Optional[str]:
        """Extrae fecha del texto de la noticia"""
        try:
            # Patrones comunes de fecha en español
            patterns = [
                r'(\d{1,2})\s+de\s+(enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)\s+de\s+(\d{4})',
                r'(\d{4})-(\d{2})-(\d{2})',
                r'(\d{2})/(\d{2})/(\d{4})'
            ]
            
            months = {
                'enero': '01', 'febrero': '02', 'marzo': '03', 'abril': '04',
                'mayo': '05', 'junio': '06', 'julio': '07', 'agosto': '08',
                'septiembre': '09', 'octubre': '10', 'noviembre': '11', 'diciembre': '12'
            }
            
            for pattern in patterns:
                match = re.search(pattern, text.lower())
                if match:
                    if 'de' in pattern:  # Formato español
                        day, month_name, year = match.groups()
                        month = months.get(month_name)
                        if month:
                            return f"{year}-{month}-{day.zfill(2)}"
                    elif '-' in pattern:  # Formato ISO
                        return match.group(0)
                    else:  # Formato DD/MM/YYYY
                        day, month, year = match.groups()
                        return f"{year}-{month}-{day}"
            
            return None
        except Exception:
            return None
    
    def scrape_article_details(self, url: str) -> Dict[str, Optional[str]]:
        """Extrae detalles adicionales de un artículo individual"""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Buscar autor - selectores para El Universal
            author = None
            author_selectors = [
                '.author-name',
                '.byline',
                '[class*="author"]',
                '.signature',
                '.firma'
            ]
            
            for selector in author_selectors:
                author_elem = soup.select_one(selector)
                if author_elem:
                    author = author_elem.get_text(strip=True)
                    if author and len(author) > 2:
                        break
            
            # Buscar fecha en el contenido del artículo
            fecha = None
            date_selectors = [
                'time[datetime]',
                '.date',
                '.fecha',
                '[class*="date"]',
                '[class*="time"]'
            ]
            
            for selector in date_selectors:
                date_elem = soup.select_one(selector)
                if date_elem:
                    # Intentar extraer de atributo datetime
                    datetime_attr = date_elem.get('datetime')
                    if datetime_attr:
                        try:
                            dt = datetime.datetime.fromisoformat(datetime_attr.replace('Z', '+00:00'))
                            fecha = dt.strftime('%Y-%m-%d')
                            break
                        except ValueError:
                            pass
                    
                    # Intentar extraer del texto
                    date_text = date_elem.get_text(strip=True)
                    if date_text:
                        fecha = self.extract_date_from_text(date_text)
                        if fecha:
                            break
            
            # Si no se encuentra fecha, usar fecha actual
            if not fecha:
                fecha = datetime.datetime.now().strftime('%Y-%m-%d')
            
            return {'autor': author, 'fecha': fecha}
            
        except Exception as e:
            logger.warning(f"Error extrayendo detalles de {url}: {e}")
            return {'autor': None, 'fecha': datetime.datetime.now().strftime('%Y-%m-%d')}
    
    def scrape_news(self, max_articles: int = 20) -> List[Dict]:
        """Extrae noticias de El Universal"""
        logger.info(f"Iniciando scraping de El Universal - objetivo: {max_articles} artículos")
        
        articles = []
        captured_ts = datetime.datetime.now(datetime.timezone.utc).isoformat()
        
        try:
            # Obtener página principal
            response = self.session.get(self.base_url, timeout=15)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Buscar enlaces de noticias - selectores más genéricos
            article_selectors = [
                'a[href*="/noticias/"]',
                'a[href*="/articulo/"]',
                'a[href*="/nota/"]',
                '.headline a',
                '.title a',
                '.news-item a',
                'h2 a',
                'h3 a'
            ]
            
            found_links = set()
            
            for selector in article_selectors:
                links = soup.select(selector)
                logger.info(f"Selector '{selector}' encontró {len(links)} enlaces")
                
                for link in links:
                    href = link.get('href')
                    if href:
                        # Construir URL completa
                        if href.startswith('/'):
                            full_url = urljoin(self.base_url, href)
                        elif href.startswith('http'):
                            full_url = href
                        else:
                            continue
                        
                        # Filtrar URLs relevantes
                        if ('eluniversal.com.mx' in full_url and 
                            any(keyword in full_url for keyword in ['/noticias/', '/articulo/', '/nota/']) and
                            full_url not in found_links):
                            
                            found_links.add(full_url)
                            
                            title = link.get_text(strip=True)
                            if title and len(title) > 15:  # Filtrar títulos muy cortos
                                articles.append({
                                    'url': full_url,
                                    'titulo': title
                                })
                                
                                if len(articles) >= max_articles:
                                    break
                
                if len(articles) >= max_articles:
                    break
            
            logger.info(f"Encontrados {len(articles)} artículos iniciales")
            
            # Si no se encontraron suficientes artículos, intentar con selectores más amplios
            if len(articles) < 5:
                logger.info("Pocos artículos encontrados, intentando selectores más amplios...")
                all_links = soup.find_all('a', href=True)
                for link in all_links:
                    href = link.get('href')
                    if href and 'eluniversal.com.mx' in href:
                        title = link.get_text(strip=True)
                        if title and len(title) > 15:
                            articles.append({
                                'url': href,
                                'titulo': title
                            })
                            if len(articles) >= max_articles:
                                break
            
            # Enriquecer con detalles adicionales (solo para los primeros artículos para evitar ser bloqueados)
            final_articles = []
            for i, article in enumerate(articles[:max_articles]):
                logger.info(f"Procesando artículo {i+1}/{min(len(articles), max_articles)}: {article['titulo'][:50]}...")
                
                # Para los primeros 5 artículos, extraer detalles completos
                if i < 5:
                    details = self.scrape_article_details(article['url'])
                else:
                    # Para el resto, usar valores por defecto para evitar ser bloqueados
                    details = {'autor': None, 'fecha': datetime.datetime.now().strftime('%Y-%m-%d')}
                
                # Crear registro completo
                record = {
                    'id': self.generate_id(article['url'], article['titulo']),
                    'titulo': article['titulo'],
                    'fecha': details['fecha'],
                    'url': article['url'],
                    'fuente': 'El Universal',
                    'autor': details['autor'],
                    'capturado_ts': captured_ts
                }
                
                final_articles.append(record)
                
                # Pausa entre requests para ser respetuoso
                if i < 5:
                    time.sleep(2)
            
            logger.info(f"Scraping completado: {len(final_articles)} artículos extraídos")
            return final_articles
            
        except Exception as e:
            logger.error(f"Error durante el scraping: {e}")
            return []

def save_to_jsonl(articles: List[Dict], filepath: str):
    """Guarda artículos en formato JSONL"""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        for article in articles:
            json.dump(article, f, ensure_ascii=False)
            f.write('\n')
    
    logger.info(f"Guardados {len(articles)} artículos en {filepath}")

def main():
    """Función principal"""
    scraper = ElUniversalScraper()
    articles = scraper.scrape_news(max_articles=20)
    
    if articles:
        output_path = 'data/raw/noticias.jsonl'
        save_to_jsonl(articles, output_path)
        print(f" Scraping completado: {len(articles)} noticias guardadas en {output_path}")
        
        # Mostrar muestra de los datos
        print("\n Muestra de los primeros 20 artículos:")
        for i, article in enumerate(articles[:20]):
            print(f"\n{i+1}. {article['titulo']}")
            print(f"   ID: {article['id']}")
            print(f"   Fecha: {article['fecha']}")
            print(f"   Autor: {article['autor'] or 'No disponible'}")
            print(f"   URL: {article['url'][:80]}...")
    else:
        print(" No se pudieron extraer noticias")

if __name__ == "__main__":
    main()
