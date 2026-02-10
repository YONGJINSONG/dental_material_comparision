import requests
from bs4 import BeautifulSoup
import time
import re
import logging
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

class LightningFastDentalScraper:
    def __init__(self, max_workers=5):
        self.logger = logging.getLogger(__name__)
        self.max_workers = max_workers
        self.session = requests.Session()
        
        # 로깅 설정
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # HTTP 세션 최적화
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # 연결 풀 설정
        adapter = requests.adapters.HTTPAdapter(
            pool_connections=10,
            pool_maxsize=20,
            max_retries=1
        )
        self.session.mount('http://', adapter)
        self.session.mount('https://', adapter)
    
    def search_all_sites_lightning_fast(self, material_name):
        """번개같이 빠른 병렬 검색"""
        sites = ["이덴트", "DV몰", "덴올", "메디컴몰", "블루팜코리아"]
        results = {}
        
        start_time = time.time()
        self.logger.info(f"번개같이 빠른 병렬 검색 시작: {material_name}")
        
        # ThreadPoolExecutor로 병렬 처리
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_site = {
                executor.submit(self._search_site_lightning_fast, site, material_name): site
                for site in sites
            }
            
            for future in as_completed(future_to_site):
                site_name = future_to_site[future]
                try:
                    site_results = future.result(timeout=10)  # 10초 타임아웃
                    results[site_name] = site_results
                    self.logger.info(f"{site_name} 검색 완료: {len(site_results)}개 결과")
                except Exception as e:
                    self.logger.error(f"{site_name} 검색 실패: {e}")
                    results[site_name] = []
        
        end_time = time.time()
        total_time = end_time - start_time
        self.logger.info(f"번개같이 빠른 병렬 검색 완료: {total_time:.2f}초 소요")
        
        return results
    
    def _search_site_lightning_fast(self, site_name, material_name):
        """사이트별 번개같이 빠른 검색"""
        try:
            if site_name == "이덴트":
                return self._search_edent_lightning_fast(material_name)
            elif site_name == "DV몰":
                return self._search_dvmall_lightning_fast(material_name)
            elif site_name == "덴올":
                return self._search_denall_lightning_fast(material_name)
            elif site_name == "메디컴몰":
                return self._search_medicommall_lightning_fast(material_name)
            elif site_name == "블루팜코리아":
                return self._search_bluepharm_lightning_fast(material_name)
            else:
                return []
        except Exception as e:
            self.logger.error(f"{site_name} 번개같이 빠른 검색 실패: {e}")
            return []
    
    def _search_edent_lightning_fast(self, material_name):
        """이덴트 번개같이 빠른 검색 (GET 방식, 개선 파싱)"""
        results = []
        try:
            # GET 방식 검색 URL
            search_url = f"https://www.edent.co.kr/search/search.php?top_search_sca_cookie=&inc_wish=1&top_stx={quote(material_name)}&top_sca=5"
            response = self.session.get(search_url, timeout=10)
            
            # HTML 저장 (디버그용)
            with open("debug_edent_lightning.html", "wb") as f:
                f.write(response.content)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                # 상품 row: tr[bgcolor]
                products = soup.select('tr[bgcolor]')
                self.logger.info(f"이덴트 상품 컨테이너 찾음: {len(products)}개")
                
                for product in products:
                    try:
                        # 상품명: a[href*="/shop/item.php"]의 텍스트
                        name_elem = product.select_one('a[href*="/shop/item.php"]')
                        if not name_elem:
                            continue
                        name = name_elem.get_text(strip=True)
                        if not name or len(name) < 2:
                            continue
                        
                        # 가격: td[align='right']에서 다양한 패턴 시도
                        price = 0
                        price_tds = product.select('td[align="right"]')
                        
                        for td in price_tds:
                            text = td.get_text()
                            import re
                            
                            # 패턴 1: "1@숫자원"
                            m = re.search(r'1@([\d,]+)원', text)
                            if m:
                                price = int(m.group(1).replace(',', ''))
                                break
                            
                            # 패턴 2: "숫자원" (1@ 없이)
                            m = re.search(r'([\d,]+)원', text)
                            if m:
                                price = int(m.group(1).replace(',', ''))
                                break
                            
                            # 패턴 3: span.impact b 내부
                            impact_elem = td.select_one('span.impact b')
                            if impact_elem:
                                impact_text = impact_elem.get_text()
                                m = re.search(r'([\d,]+)원', impact_text)
                                if m:
                                    price = int(m.group(1).replace(',', ''))
                                    break
                        
                        # 가격이 없으면 다른 td에서 찾기
                        if price == 0:
                            all_tds = product.select('td')
                            for td in all_tds:
                                text = td.get_text()
                                m = re.search(r'([\d,]+)원', text)
                                if m:
                                    price = int(m.group(1).replace(',', ''))
                                    break
                        
                        if price > 0:
                            results.append({'name': name, 'price': price, 'site': '이덴트'})
                            self.logger.info(f"이덴트 상품: {name} - {price:,}원")
                            
                    except Exception as e:
                        self.logger.debug(f"이덴트 상품 파싱 오류: {e}")
                        continue
                        
        except Exception as e:
            self.logger.error(f"이덴트 번개같이 빠른 검색 실패: {e}")
        return results
    
    def _search_dvmall_lightning_fast(self, material_name):
        """DV몰 번개같이 빠른 검색 (개선)"""
        results = []
        try:
            # DV몰 직접 검색 URL (기존에 성공했던 패턴)
            search_url = f"https://www.dvmall.co.kr/search-result?query={quote(material_name)}&page=1&searchType=0"
            
            response = self.session.get(search_url, timeout=10)
            
            # HTML 저장 (디버그용)
            with open("debug_dvmall_lightning.html", "wb") as f:
                f.write(response.content)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # DV몰 상품 컨테이너 (더 구체적인 선택자)
                products = soup.select('.Search-pc__item, .product-item, [class*="product"], [class*="item"]')
                
                if not products:
                    # 대안 선택자
                    products = soup.select('div[class*="product"], li[class*="product"], div[class*="item"], li[class*="item"]')
                
                self.logger.info(f"DV몰 상품 컨테이너 찾음: {len(products)}개")
                
                for product in products:
                    try:
                        # 상품명 추출
                        name = None
                        name_selectors = [
                            '[class*="desc"]', '[class*="name"]', '[class*="title"]',
                            'h3', 'h4', 'h5', 'a', '.product-name', '.item-name'
                        ]
                        
                        for selector in name_selectors:
                            name_elem = product.select_one(selector)
                            if name_elem:
                                name = name_elem.get_text(strip=True)
                                if name and len(name) > 2:
                                    break
                        
                        if not name:
                            continue
                        
                        # 가격 추출
                        price = 0
                        price_selectors = [
                            '[class*="price"]', '[class*="cost"]', '[class*="amount"]',
                            '.price', '.cost', '.amount', 'span[class*="price"]'
                        ]
                        
                        for selector in price_selectors:
                            price_elem = product.select_one(selector)
                            if price_elem:
                                price_text = price_elem.get_text(strip=True)
                                import re
                                price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
                                if price_match:
                                    price = int(price_match.group().replace(',', ''))
                                    break
                        
                        if price > 0:
                            results.append({'name': name, 'price': price, 'site': 'DV몰'})
                            self.logger.info(f"DV몰 상품: {name} - {price:,}원")
                            
                    except Exception as e:
                        self.logger.debug(f"DV몰 상품 파싱 오류: {e}")
                        continue
                        
        except Exception as e:
            self.logger.error(f"DV몰 번개같이 빠른 검색 실패: {e}")
        
        return results
    
    def _search_medicommall_lightning_fast(self, material_name):
        """메디컴몰 번개같이 빠른 검색 (개선)"""
        results = []
        try:
            # 메디컴몰 직접 검색 URL
            search_url = f"https://www.medicommall.co.kr/search?keyword={quote(material_name)}"
            
            response = self.session.get(search_url, timeout=10)
            
            # HTML 저장 (디버그용)
            with open("debug_medicommall_lightning.html", "wb") as f:
                f.write(response.content)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # 메디컴몰 상품 컨테이너
                products = soup.select('div.item-display li, .item, .product, [class*="item"], [class*="product"]')
                
                self.logger.info(f"메디컴몰 상품 컨테이너 찾음: {len(products)}개")
                
                for product in products:
                    try:
                        # 상품명 추출
                        name = None
                        name_selectors = [
                            '.item-name', '.name', '.title', 'h3', 'h4', 'a',
                            '[class*="name"]', '[class*="title"]'
                        ]
                        
                        for selector in name_selectors:
                            name_elem = product.select_one(selector)
                            if name_elem:
                                name = name_elem.get_text(strip=True)
                                if name and len(name) > 2:
                                    break
                        
                        if not name:
                            continue
                        
                        # 가격 추출
                        price = 0
                        price_selectors = [
                            '.price', '.cost', '.amount', '[class*="price"]',
                            'span[class*="price"]', 'b', 'strong'
                        ]
                        
                        for selector in price_selectors:
                            price_elem = product.select_one(selector)
                            if price_elem:
                                price_text = price_elem.get_text(strip=True)
                                import re
                                price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
                                if price_match:
                                    price = int(price_match.group().replace(',', ''))
                                    break
                        
                        if price > 0:
                            results.append({'name': name, 'price': price, 'site': '메디컴몰'})
                            self.logger.info(f"메디컴몰 상품: {name} - {price:,}원")
                            
                    except Exception as e:
                        self.logger.debug(f"메디컴몰 상품 파싱 오류: {e}")
                        continue
                        
        except Exception as e:
            self.logger.error(f"메디컴몰 번개같이 빠른 검색 실패: {e}")
        
        return results
    
    def _search_denall_lightning_fast(self, material_name):
        """덴올 번개같이 빠른 검색"""
        results = []
        try:
            # 덴올은 로그인이 필요하므로 간단한 검색만 시도
            search_url = f"https://www.denall.com/search?keyword={quote(material_name)}"
            
            response = self.session.get(search_url, timeout=5)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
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
            self.logger.error(f"덴올 번개같이 빠른 검색 실패: {e}")
        
        return results
    
    def _search_bluepharm_lightning_fast(self, material_name):
        """블루팜코리아 번개같이 빠른 검색"""
        results = []
        try:
            # 블루팜코리아는 로그인이 필요하므로 간단한 검색만 시도
            search_url = f"https://bluepharmkorea.co.kr/search?keyword={quote(material_name)}"
            
            response = self.session.get(search_url, timeout=5)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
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
            self.logger.error(f"블루팜코리아 번개같이 빠른 검색 실패: {e}")
        
        return results

# 테스트 함수
def test_lightning_fast_scraper():
    scraper = LightningFastDentalScraper(max_workers=5)
    try:
        results = scraper.search_all_sites_lightning_fast("마스크")
        print(f"검색 결과: {len(results)}개 사이트")
        for site, site_results in results.items():
            print(f"{site}: {len(site_results)}개 상품")
            for i, item in enumerate(site_results[:3]):
                print(f"  {i+1}. {item['name']} - {item['price']:,}원")
    except Exception as e:
        print(f"테스트 실패: {e}")

if __name__ == "__main__":
    test_lightning_fast_scraper() 