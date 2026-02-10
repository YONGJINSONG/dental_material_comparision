from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup
import time
import re
import logging
import os
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
from queue import Queue
import requests
from urllib.parse import quote

class UltraFastDentalScraper:
    def __init__(self, headless=True, max_workers=3):
        self.logger = logging.getLogger(__name__)
        self.headless = headless
        self.max_workers = max_workers
        self.drivers = {}  # 사이트별 WebDriver 재사용
        self.driver_lock = threading.Lock()
        self.session = requests.Session()  # HTTP 세션 재사용
        
        # 로깅 설정
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # 성능 최적화를 위한 설정
        self.timeout_short = 3  # 짧은 타임아웃
        self.timeout_medium = 5  # 중간 타임아웃
        self.timeout_long = 10  # 긴 타임아웃
    
    def get_driver(self, site_name):
        """사이트별 WebDriver 재사용"""
        with self.driver_lock:
            if site_name not in self.drivers or self.drivers[site_name] is None:
                self.drivers[site_name] = self._create_driver()
            return self.drivers[site_name]
    
    def _create_driver(self):
        """최적화된 WebDriver 생성"""
        try:
            edge_options = Options()
            if self.headless:
                edge_options.add_argument("--headless")
            
            # 성능 최적화 옵션들
            edge_options.add_argument("--no-sandbox")
            edge_options.add_argument("--disable-dev-shm-usage")
            edge_options.add_argument("--disable-gpu")
            edge_options.add_argument("--disable-web-security")
            edge_options.add_argument("--disable-features=VizDisplayCompositor")
            edge_options.add_argument("--disable-features=EdgeLLM")
            edge_options.add_argument("--disable-features=OnDeviceModel")
            edge_options.add_argument("--disable-logging")
            edge_options.add_argument("--log-level=3")
            edge_options.add_argument("--silent")
            edge_options.add_argument("--disable-background-timer-throttling")
            edge_options.add_argument("--disable-backgrounding-occluded-windows")
            edge_options.add_argument("--disable-renderer-backgrounding")
            edge_options.add_argument("--disable-features=TranslateUI")
            edge_options.add_argument("--disable-ipc-flooding-protection")
            edge_options.add_argument("--disable-extensions")
            edge_options.add_argument("--disable-plugins")
            edge_options.add_argument("--disable-images")  # 이미지 로딩 비활성화로 속도 향상
            edge_options.add_argument("--memory-pressure-off")
            edge_options.add_argument("--max_old_space_size=4096")
            edge_options.add_argument("--disable-javascript")  # JavaScript 비활성화 (필요시 제거)
            
            edge_options.add_experimental_option('excludeSwitches', ['enable-logging'])
            edge_options.add_experimental_option('useAutomationExtension', False)
            edge_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
            
            driver = webdriver.Edge(options=edge_options)
            driver.implicitly_wait(2)  # 암시적 대기 시간 최소화
            driver.set_page_load_timeout(self.timeout_medium)
            
            return driver
        except Exception as e:
            self.logger.error(f"WebDriver 생성 실패: {e}")
            return None
    
    def search_all_sites_ultra_fast(self, material_name):
        """초고속 병렬 검색"""
        sites = ["이덴트", "DV몰", "덴올", "메디컴몰", "블루팜코리아"]
        results = {}
        
        start_time = time.time()
        self.logger.info(f"초고속 병렬 검색 시작: {material_name}")
        
        # ThreadPoolExecutor로 병렬 처리
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_site = {
                executor.submit(self._search_site_ultra_fast, site, material_name): site
                for site in sites
            }
            
            for future in as_completed(future_to_site):
                site_name = future_to_site[future]
                try:
                    site_results = future.result(timeout=20)  # 20초 타임아웃
                    results[site_name] = site_results
                    self.logger.info(f"{site_name} 검색 완료: {len(site_results)}개 결과")
                except Exception as e:
                    self.logger.error(f"{site_name} 검색 실패: {e}")
                    results[site_name] = []
        
        end_time = time.time()
        total_time = end_time - start_time
        self.logger.info(f"초고속 병렬 검색 완료: {total_time:.2f}초 소요")
        
        return results
    
    def _search_site_ultra_fast(self, site_name, material_name):
        """사이트별 초고속 검색"""
        try:
            if site_name == "이덴트":
                return self._search_edent_ultra_fast(material_name)
            elif site_name == "DV몰":
                return self._search_dvmall_ultra_fast(material_name)
            elif site_name == "덴올":
                return self._search_denall_ultra_fast(material_name)
            elif site_name == "메디컴몰":
                return self._search_medicommall_ultra_fast(material_name)
            elif site_name == "블루팜코리아":
                return self._search_bluepharm_ultra_fast(material_name)
            else:
                return []
        except Exception as e:
            self.logger.error(f"{site_name} 초고속 검색 실패: {e}")
            return []
    
    def _search_edent_ultra_fast(self, material_name):
        """이덴트 초고속 검색 (HTTP 우선)"""
        results = []
        try:
            # HTTP 요청으로 먼저 시도 (가장 빠름)
            search_url = f"https://www.edent.co.kr/search/search.php?top_search_sca_cookie=&inc_wish=1&top_stx={quote(material_name)}&top_sca=5"
            
            try:
                response = self.session.get(search_url, timeout=self.timeout_short)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    products = soup.select('tr[bgcolor="#FFFFFF"], tr[bgcolor="#ffffff"], tr[bgcolor="#F8F8F8"], tr[bgcolor="#f8f8f8"]')
                    
                    for product in products[:15]:  # 상위 15개만 처리
                        try:
                            name_elem = product.select_one('td a[href*="/shop/item.php"]')
                            if name_elem:
                                name = name_elem.get_text(strip=True)
                                if name and len(name) > 2:
                                    # 가격 추출
                                    price = 0
                                    price_elem = product.select_one('td[align="right"] b, td[align="right"] span.impact b')
                                    if price_elem:
                                        price_text = price_elem.get_text(strip=True)
                                        if "@" in price_text:
                                            price_parts = price_text.split("@")
                                            if len(price_parts) > 1:
                                                price_text = price_parts[1]
                                        
                                        price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
                                        if price_match:
                                            price = int(price_match.group().replace(',', ''))
                                    
                                    if name and price > 0:
                                        results.append({'name': name, 'price': price, 'site': '이덴트'})
                        except:
                            continue
                    
                    if results:
                        self.logger.info(f"이덴트 HTTP 검색 성공: {len(results)}개")
                        return results
            except:
                pass
            
            # HTTP 실패시 WebDriver 사용
            driver = self.get_driver("이덴트")
            if not driver:
                return results
            
            driver.get(search_url)
            time.sleep(0.5)  # 대기 시간 최소화
            
            # 알림창 처리
            try:
                alert = driver.switch_to.alert
                alert.accept()
            except:
                pass
            
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            products = soup.select('tr[bgcolor="#FFFFFF"], tr[bgcolor="#ffffff"], tr[bgcolor="#F8F8F8"], tr[bgcolor="#f8f8f8"]')
            
            for product in products[:15]:
                try:
                    name_elem = product.select_one('td a[href*="/shop/item.php"]')
                    if name_elem:
                        name = name_elem.get_text(strip=True)
                        if name and len(name) > 2:
                            price = 0
                            price_elem = product.select_one('td[align="right"] b, td[align="right"] span.impact b')
                            if price_elem:
                                price_text = price_elem.get_text(strip=True)
                                if "@" in price_text:
                                    price_parts = price_text.split("@")
                                    if len(price_parts) > 1:
                                        price_text = price_parts[1]
                                
                                price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
                                if price_match:
                                    price = int(price_match.group().replace(',', ''))
                            
                            if name and price > 0:
                                results.append({'name': name, 'price': price, 'site': '이덴트'})
                except:
                    continue
                    
        except Exception as e:
            self.logger.error(f"이덴트 초고속 검색 실패: {e}")
        
        return results
    
    def _search_dvmall_ultra_fast(self, material_name):
        """DV몰 초고속 검색 (HTTP 우선)"""
        results = []
        try:
            # HTTP 요청으로 먼저 시도
            search_url = f"https://www.dvmall.co.kr/search-result?query={quote(material_name)}&page=1&searchType=0"
            
            try:
                response = self.session.get(search_url, timeout=self.timeout_short)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    products = soup.select('[class*="Search-pc__item"], [class*="product"], div[class*="item"], li[class*="item"]')
                    
                    for product in products[:15]:
                        try:
                            name_elem = product.select_one('[class*="desc"], [class*="name"], h3, h4, a')
                            if name_elem:
                                name = name_elem.get_text(strip=True)
                                if name and len(name) > 2:
                                    price = 0
                                    price_elem = product.select_one('[class*="price"], [class*="cost"], [class*="amount"]')
                                    if price_elem:
                                        price_text = price_elem.get_text(strip=True)
                                        price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
                                        if price_match:
                                            price = int(price_match.group().replace(',', ''))
                                    
                                    if price > 0:
                                        results.append({'name': name, 'price': price, 'site': 'DV몰'})
                        except:
                            continue
                    
                    if results:
                        self.logger.info(f"DV몰 HTTP 검색 성공: {len(results)}개")
                        return results
            except:
                pass
            
            # WebDriver 사용
            driver = self.get_driver("DV몰")
            if not driver:
                return results
            
            driver.get(search_url)
            time.sleep(1)
            
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            products = soup.select('[class*="Search-pc__item"], [class*="product"], div[class*="item"], li[class*="item"]')
            
            for product in products[:15]:
                try:
                    name_elem = product.select_one('[class*="desc"], [class*="name"], h3, h4, a')
                    if name_elem:
                        name = name_elem.get_text(strip=True)
                        if name and len(name) > 2:
                            price = 0
                            price_elem = product.select_one('[class*="price"], [class*="cost"], [class*="amount"]')
                            if price_elem:
                                price_text = price_elem.get_text(strip=True)
                                price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
                                if price_match:
                                    price = int(price_match.group().replace(',', ''))
                            
                            if price > 0:
                                results.append({'name': name, 'price': price, 'site': 'DV몰'})
                except:
                    continue
                    
        except Exception as e:
            self.logger.error(f"DV몰 초고속 검색 실패: {e}")
        
        return results
    
    def _search_medicommall_ultra_fast(self, material_name):
        """메디컴몰 초고속 검색"""
        results = []
        try:
            driver = self.get_driver("메디컴몰")
            if not driver:
                return results
            
            # 메인 페이지로 이동
            driver.get("https://www.medicommall.co.kr")
            time.sleep(0.5)
            
            # 검색창 찾기 및 검색
            try:
                search_input = WebDriverWait(driver, self.timeout_short).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "input[name='keyword']"))
                )
                search_input.clear()
                search_input.send_keys(material_name)
                
                search_button = driver.find_element(By.CSS_SELECTOR, "input#btnSearchTop")
                search_button.click()
                time.sleep(1)
                
                soup = BeautifulSoup(driver.page_source, 'html.parser')
                products = soup.select('div.item-display li')
                
                for product in products[:10]:
                    try:
                        name_elem = product.select_one('.item-name, .name, h3, h4, a')
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name and len(name) > 2:
                                price = 0
                                price_elem = product.select_one('.price, .cost, .amount, [class*="price"]')
                                if price_elem:
                                    price_text = price_elem.get_text(strip=True)
                                    price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
                                    if price_match:
                                        price = int(price_match.group().replace(',', ''))
                                
                                if price > 0:
                                    results.append({'name': name, 'price': price, 'site': '메디컴몰'})
                    except:
                        continue
                        
            except Exception as e:
                self.logger.error(f"메디컴몰 검색 실패: {e}")
                
        except Exception as e:
            self.logger.error(f"메디컴몰 초고속 검색 실패: {e}")
        
        return results
    
    def _search_denall_ultra_fast(self, material_name):
        """덴올 초고속 검색"""
        results = []
        try:
            driver = self.get_driver("덴올")
            if not driver:
                return results
            
            # 덴올 메인 페이지
            driver.get("https://www.denall.com")
            time.sleep(0.5)
            
            # 알림창 처리
            try:
                alert = driver.switch_to.alert
                alert.accept()
            except:
                pass
            
            # 검색 시도
            try:
                search_input = WebDriverWait(driver, self.timeout_short).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "input[name='keyword'], input[type='text']"))
                )
                search_input.clear()
                search_input.send_keys(material_name)
                
                search_button = driver.find_element(By.CSS_SELECTOR, "input[type='submit'], button[type='submit'], .search-btn")
                search_button.click()
                time.sleep(1)
                
                soup = BeautifulSoup(driver.page_source, 'html.parser')
                products = soup.select('.item, .product, .search-result, [class*="item"], [class*="product"]')
                
                for product in products[:10]:
                    try:
                        name_elem = product.select_one('.name, .title, h3, h4, a')
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name and len(name) > 2:
                                price = 0
                                price_elem = product.select_one('.price, .cost, .amount, [class*="price"]')
                                if price_elem:
                                    price_text = price_elem.get_text(strip=True)
                                    price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
                                    if price_match:
                                        price = int(price_match.group().replace(',', ''))
                                
                                if price > 0:
                                    results.append({'name': name, 'price': price, 'site': '덴올'})
                    except:
                        continue
                        
            except Exception as e:
                self.logger.error(f"덴올 검색 실패: {e}")
                
        except Exception as e:
            self.logger.error(f"덴올 초고속 검색 실패: {e}")
        
        return results
    
    def _search_bluepharm_ultra_fast(self, material_name):
        """블루팜코리아 초고속 검색"""
        results = []
        try:
            driver = self.get_driver("블루팜코리아")
            if not driver:
                return results
            
            # 블루팜코리아 메인 페이지
            driver.get("https://bluepharmkorea.co.kr")
            time.sleep(0.5)
            
            # 검색 시도
            try:
                search_input = WebDriverWait(driver, self.timeout_short).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "input[name='keyword'], input[type='text'], input[placeholder*='검색']"))
                )
                search_input.clear()
                search_input.send_keys(material_name)
                
                search_button = driver.find_element(By.CSS_SELECTOR, "input[type='submit'], button[type='submit'], .search-btn, button")
                search_button.click()
                time.sleep(1)
                
                soup = BeautifulSoup(driver.page_source, 'html.parser')
                products = soup.select('.item, .product, .search-result, [class*="item"], [class*="product"]')
                
                for product in products[:10]:
                    try:
                        name_elem = product.select_one('.name, .title, h3, h4, a')
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name and len(name) > 2:
                                price = 0
                                price_elem = product.select_one('.price, .cost, .amount, [class*="price"]')
                                if price_elem:
                                    price_text = price_elem.get_text(strip=True)
                                    price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
                                    if price_match:
                                        price = int(price_match.group().replace(',', ''))
                                
                                if price > 0:
                                    results.append({'name': name, 'price': price, 'site': '블루팜코리아'})
                    except:
                        continue
                        
            except Exception as e:
                self.logger.error(f"블루팜코리아 검색 실패: {e}")
                
        except Exception as e:
            self.logger.error(f"블루팜코리아 초고속 검색 실패: {e}")
        
        return results
    
    def close_all_drivers(self):
        """모든 WebDriver 종료"""
        with self.driver_lock:
            for site_name, driver in self.drivers.items():
                if driver:
                    try:
                        driver.quit()
                    except:
                        pass
            self.drivers.clear()
    
    def __del__(self):
        """소멸자에서 WebDriver 정리"""
        self.close_all_drivers()

# 테스트 함수
def test_ultra_fast_scraper():
    scraper = UltraFastDentalScraper(headless=True, max_workers=3)
    try:
        results = scraper.search_all_sites_ultra_fast("마스크")
        print(f"검색 결과: {len(results)}개 사이트")
        for site, site_results in results.items():
            print(f"{site}: {len(site_results)}개 상품")
            for i, item in enumerate(site_results[:3]):
                print(f"  {i+1}. {item['name']} - {item['price']:,}원")
    finally:
        scraper.close_all_drivers()

if __name__ == "__main__":
    test_ultra_fast_scraper() 