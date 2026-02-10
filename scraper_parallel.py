#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
병렬 처리를 지원하는 치과 재료 스크래퍼
멀티스레딩을 사용하여 여러 사이트를 동시에 검색
"""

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
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from queue import Queue
import copy

class ParallelDentalScraper:
    def __init__(self, max_workers=3, headless=True):
        """
        병렬 처리 스크래퍼 초기화
        max_workers: 동시에 실행할 최대 스레드 수
        """
        self.max_workers = max_workers
        self.headless = headless
        self.logger = logging.getLogger(__name__)
        
        # 로깅 설정
        logging.basicConfig(level=logging.INFO)
        
        # 스레드별 드라이버 저장소
        self.drivers = {}
        self.driver_locks = {}
        
    def get_driver_for_thread(self, thread_id):
        """스레드별 WebDriver 생성"""
        if thread_id not in self.drivers:
            try:
                edge_options = Options()
                if self.headless:
                    edge_options.add_argument("--headless")
                edge_options.add_argument("--no-sandbox")
                edge_options.add_argument("--disable-dev-shm-usage")
                edge_options.add_argument("--disable-gpu")
                edge_options.add_argument("--window-size=1920,1080")
                edge_options.add_argument("--disable-features=EdgeLLM")
                edge_options.add_argument("--disable-features=OnDeviceModel")
                edge_options.add_argument("--disable-logging")
                edge_options.add_argument("--log-level=3")
                edge_options.add_argument("--silent")
                edge_options.add_experimental_option('excludeSwitches', ['enable-logging'])
                edge_options.add_experimental_option('useAutomationExtension', False)
                
                driver = webdriver.Edge(options=edge_options)
                driver.implicitly_wait(5)  # 대기 시간 단축
                driver.set_page_load_timeout(20)  # 타임아웃 단축
                
                self.drivers[thread_id] = driver
                self.driver_locks[thread_id] = threading.Lock()
                
                self.logger.info(f"스레드 {thread_id}용 WebDriver 생성 완료")
                
            except Exception as e:
                self.logger.error(f"스레드 {thread_id}용 WebDriver 생성 실패: {e}")
                return None
                
        return self.drivers[thread_id]
    
    def search_single_site(self, site_info, material_name):
        """단일 사이트 검색 (스레드별 실행)"""
        thread_id = threading.current_thread().ident
        driver = self.get_driver_for_thread(thread_id)
        
        if not driver:
            return {'site': site_info['name'], 'results': [], 'error': 'WebDriver 초기화 실패'}
        
        try:
            site_name = site_info['name']
            url = site_info['url']
            username = site_info.get('username', '')
            password = site_info.get('password', '')
            
            self.logger.info(f"[{site_name}] 검색 시작: {material_name}")
            
            # 사이트별 검색 메서드 호출
            if site_name == "이덴트":
                results = self._search_edent_parallel(driver, material_name, username, password)
            elif site_name == "DV몰":
                results = self._search_dvmall_parallel(driver, material_name, username, password)
            elif site_name == "덴올":
                results = self._search_denall_parallel(driver, material_name, username, password)
            elif site_name == "메디컴몰":
                results = self._search_medicommall_parallel(driver, material_name, username, password)
            elif site_name in ["블루팜코리아", "블루팜"]:
                results = self._search_bluepharm_parallel(driver, material_name, username, password)
            else:
                results = []
            
            self.logger.info(f"[{site_name}] 검색 완료: {len(results)}개 결과")
            return {'site': site_name, 'results': results, 'error': None}
            
        except Exception as e:
            self.logger.error(f"[{site_info['name']}] 검색 실패: {e}")
            return {'site': site_info['name'], 'results': [], 'error': str(e)}
    
    def search_materials_parallel(self, sites, material_name):
        """병렬 검색 실행"""
        self.logger.info(f"병렬 검색 시작: {material_name} (최대 {self.max_workers}개 스레드)")
        
        all_results = []
        
        # ThreadPoolExecutor를 사용한 병렬 처리
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # 각 사이트별로 검색 작업 제출
            future_to_site = {
                executor.submit(self.search_single_site, site, material_name): site 
                for site in sites
            }
            
            # 완료된 작업들 처리
            for future in as_completed(future_to_site):
                site = future_to_site[future]
                try:
                    result = future.result()
                    if result['error']:
                        self.logger.warning(f"[{result['site']}] 오류: {result['error']}")
                    else:
                        all_results.extend(result['results'])
                        
                except Exception as e:
                    self.logger.error(f"[{site['name']}] 예외 발생: {e}")
        
        self.logger.info(f"병렬 검색 완료: 총 {len(all_results)}개 결과")
        return all_results
    
    def _search_edent_parallel(self, driver, material_name, username, password):
        """이덴트 병렬 검색 (보안 절차 우회 + 개선된 가격 파싱 버전)"""
        results = []
        try:
            # 보안 우회를 위한 추가 옵션 설정
            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            # 메인 페이지로 직접 이동
            driver.get("https://www.edent.co.kr")
            time.sleep(3)
            
            # 보안 페이지 확인 및 대기
            page_source = driver.page_source
            if "자동등록방지를 위해 보안절차를 거치고 있습니다" in page_source:
                self.logger.info("이덴트 보안 절차 감지, 대기 중...")
                time.sleep(8)  # 보안 절차 대기
                driver.refresh()
                time.sleep(3)
                
                # 다시 확인
                page_source = driver.page_source
                if "자동등록방지를 위해 보안절차를 거치고 있습니다" in page_source:
                    self.logger.warning("이덴트 보안 절차 우회 실패")
                    return results
            
            # 검색창 찾기
            try:
                search_box = driver.find_element(By.CSS_SELECTOR, "input[name='top_stx']")
                search_box.clear()
                search_box.send_keys(material_name)
                
                # 검색 버튼 클릭
                search_btn = driver.find_element(By.CSS_SELECTOR, "img[src='/images/btn_sch_down.gif']")
                search_btn.click()
                time.sleep(3)
                
                # 결과 파싱
                soup = BeautifulSoup(driver.page_source, 'html.parser')
                
                # 이덴트 상품 링크 찾기
                product_links = soup.select('a[href*="/shop/item.php?pd_idx="]')
                
                # 가격 정보를 별도로 수집 (모든 <b> 태그에서)
                price_elements = soup.select('b')
                price_texts = []
                for elem in price_elements:
                    text = elem.get_text(strip=True)
                    if text and ('원' in text or '@' in text):
                        price_texts.append(text)
                
                # 상품과 가격 매칭
                for i, link in enumerate(product_links[:20]):  # 최대 20개만 처리
                    try:
                        # 상품명 추출
                        name = link.get_text(strip=True)
                        if not name or len(name) < 2:
                            continue
                        
                        # 가격 정보 매칭 (순서대로)
                        price = 0
                        if i < len(price_texts):
                            price_text = price_texts[i]
                            # '1@3,200원' 형태에서 가격만 추출
                            if '@' in price_text:
                                price_text = price_text.split('@')[-1]
                            price = self._extract_price(price_text)
                        
                        # 이미지 URL 추출 (이덴트 병렬 검색)
                        image = ""
                        try:
                            # 상품 링크에서 이미지 찾기
                            parent = link.parent
                            img_elem = parent.select_one('img') if hasattr(parent, 'select_one') else None
                            if not img_elem:
                                # 상위 요소에서 이미지 찾기
                                for _ in range(3):
                                    if parent:
                                        img_elem = parent.select_one('img') if hasattr(parent, 'select_one') else None
                                        if img_elem:
                                            break
                                        parent = parent.parent if hasattr(parent, 'parent') else None
                            
                            if img_elem and 'src' in img_elem.attrs:
                                image = img_elem['src']
                                if image and not image.startswith('http'):
                                    image = f"https://www.edent.co.kr{image}"
                        except Exception as e:
                            self.logger.debug(f"이덴트 이미지 추출 실패: {e}")
                        
                        if name:
                            results.append({
                                'name': name,
                                'price': price,
                                'site': '이덴트',
                                'image': image
                            })
                    except Exception as e:
                        self.logger.debug(f"이덴트 상품 파싱 실패: {e}")
                        continue
                        
            except Exception as e:
                self.logger.warning(f"이덴트 검색 중 오류: {e}")
                
        except Exception as e:
            self.logger.error(f"이덴트 검색 실패: {e}")
            
        return results
    
    def _search_dvmall_parallel(self, driver, material_name, username, password):
        """DV몰 병렬 검색 (최적화된 버전)"""
        results = []
        try:
            # 메인 페이지로 직접 이동
            driver.get("https://www.dvmall.co.kr")
            time.sleep(2)
            
            # 모달 닫기 시도
            try:
                # JavaScript로 모달 닫기
                driver.execute_script("""
                    var modals = document.querySelectorAll('[class*="modal"], [class*="Modal"]');
                    for (var i = 0; i < modals.length; i++) {
                        if (modals[i].style.display !== 'none') {
                            modals[i].style.display = 'none';
                        }
                    }
                """)
                time.sleep(1)
                
                # ESC 키로 모달 닫기
                from selenium.webdriver.common.keys import Keys
                driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
                time.sleep(1)
                
                # 추가적인 모달 닫기 시도
                try:
                    # 모달 닫기 버튼 찾기
                    close_buttons = driver.find_elements(By.CSS_SELECTOR, "[class*='close'], [class*='Close'], button[class*='close']")
                    for button in close_buttons:
                        if button.is_displayed():
                            driver.execute_script("arguments[0].click();", button)
                            time.sleep(1)
                            break
                except:
                    pass
                
                # 페이지 새로고침으로 모달 제거
                driver.refresh()
                time.sleep(3)
                
            except:
                pass
            
            # 검색창 찾기 (분석 결과 기반)
            try:
                search_box = driver.find_element(By.CSS_SELECTOR, "input[name='searchWord']")
                search_box.clear()
                search_box.send_keys(material_name)
                
                # 검색 버튼 클릭
                search_btn = driver.find_element(By.CSS_SELECTOR, "img[src='/Assets/img/ico/search-red.png']")
                driver.execute_script("arguments[0].click();", search_btn)
                time.sleep(3)
                
                # 결과 파싱
                soup = BeautifulSoup(driver.page_source, 'html.parser')
                
                # DV몰 실제 상품 컨테이너 선택자 (로그 분석 결과)
                products = soup.select('[class*="product"]')
                
                if not products:
                    # 대체 선택자 시도
                    products = soup.select('div[class*="item"]')
                
                for product in products[:10]:
                    try:
                        # DV몰 실제 구조에 맞는 선택자
                        name_elem = product.select_one('[class*="desc"]') or product.select_one('[class*="name"]') or product.select_one('h3') or product.select_one('h4')
                        price_elem = product.select_one('[class*="price"]') or product.select_one('[class*="cost"]') or product.select_one('strong')
                        
                        if name_elem and price_elem:
                            name = name_elem.get_text(strip=True)
                            price_text = price_elem.get_text(strip=True)
                            price = self._extract_price(price_text)
                            
                            # 이미지 URL 추출 (DV몰 병렬 검색)
                            image = ""
                            img_elem = product.select_one('img')
                            if img_elem and 'src' in img_elem.attrs:
                                image = img_elem['src']
                                if image and not image.startswith('http'):
                                    image = f"https://www.dvmall.co.kr{image}"
                            
                            # 상품 상세 페이지 링크 추출
                            link = ""
                            link_elem = product.select_one('a')
                            if link_elem and 'href' in link_elem.attrs:
                                link = link_elem['href']
                                if link and not link.startswith('http'):
                                    link = f"https://www.dvmall.co.kr{link}"
                            
                            if name and price > 0:
                                results.append({
                                    'name': name,
                                    'price': price,
                                    'site': 'DV몰',
                                    'image': image,
                                    'link': link
                                })
                    except Exception as e:
                        self.logger.debug(f"DV몰 상품 파싱 실패: {e}")
                        continue
                        
            except Exception as e:
                self.logger.warning(f"DV몰 검색 중 오류: {e}")
                
        except Exception as e:
            self.logger.error(f"DV몰 검색 실패: {e}")
            
        return results
    
    def _search_bluepharm_parallel(self, driver, material_name, username, password):
        """블루팜코리아 병렬 검색 (최적화된 버전)"""
        results = []
        try:
            # 메인 페이지로 이동
            driver.get("https://bluepharmkorea.co.kr/")
            time.sleep(2)
            
            # 로그인 시도 (빠른 로그인)
            if username and password:
                try:
                    # 로그인 버튼 클릭
                    login_button = None
                    buttons = driver.find_elements(By.TAG_NAME, "button")
                    for button in buttons:
                        if button.text.strip() == "로그인" and button.is_displayed():
                            login_button = button
                            break
                    
                    if login_button:
                        driver.execute_script("arguments[0].click();", login_button)
                        time.sleep(2)
                        
                        # 로그인 폼 입력
                        username_field = driver.find_element(By.CSS_SELECTOR, "input[name='login_id']")
                        password_field = driver.find_element(By.CSS_SELECTOR, "input[name='login_password']")
                        
                        username_field.clear()
                        username_field.send_keys(username)
                        password_field.clear()
                        password_field.send_keys(password)
                        
                        # 로그인 버튼 클릭
                        submit_buttons = driver.find_elements(By.TAG_NAME, "button")
                        for button in submit_buttons:
                            if button.text.strip() == "로그인":
                                driver.execute_script("arguments[0].click();", button)
                                time.sleep(3)
                                break
                                
                except Exception as e:
                    self.logger.warning(f"블루팜코리아 로그인 실패: {e}")
            
            # 검색 실행
            try:
                # 검색창 찾기 시도
                search_selectors = [
                    "input[name='search_word']",
                    "input[name='keyword']",
                    "input[name='q']",
                    "input[placeholder*='검색']",
                    "input[class*='search']"
                ]
                
                search_box = None
                for selector in search_selectors:
                    try:
                        search_box = driver.find_element(By.CSS_SELECTOR, selector)
                        break
                    except:
                        continue
                
                if search_box:
                    search_box.clear()
                    search_box.send_keys(material_name)
                    
                    # 검색 버튼 클릭
                    search_btn_selectors = [
                        "input[type='submit']",
                        "button[type='submit']",
                        "input[value*='검색']",
                        "button[class*='search']",
                        "input#btnSearchTop"
                    ]
                    
                    for selector in search_btn_selectors:
                        try:
                            search_btn = driver.find_element(By.CSS_SELECTOR, selector)
                            search_btn.click()
                            time.sleep(3)
                            break
                        except:
                            continue
                else:
                    # 검색창이 없으면 직접 검색 URL로 이동
                    search_url = f"https://bluepharmkorea.co.kr/search?search_word={material_name}"
                    driver.get(search_url)
                    time.sleep(3)
                
                # 결과 파싱
                soup = BeautifulSoup(driver.page_source, 'html.parser')
                
                # 블루팜코리아 실제 상품 컨테이너 선택자 (로그 분석 결과)
                products = soup.select('div.item')
                
                if not products:
                    # 대체 선택자 시도
                    products = soup.select('[class*="product"]') or soup.select('[class*="item"]')
                
                for product in products[:10]:
                    try:
                        # 블루팜코리아 실제 구조에 맞는 선택자
                        name_elem = product.select_one('[class*="name"]') or product.select_one('h3') or product.select_one('h4') or product.select_one('a')
                        price_elem = product.select_one('[class*="price"]') or product.select_one('[class*="cost"]') or product.select_one('strong') or product.select_one('em')
                        
                        if name_elem and price_elem:
                            name = name_elem.get_text(strip=True)
                            price_text = price_elem.get_text(strip=True)
                            price = self._extract_price(price_text)
                            
                            # 이미지 URL 추출 (블루팜코리아 병렬 검색)
                            image = ""
                            try:
                                img_elem = product.select_one('img')
                                if img_elem and 'src' in img_elem.attrs:
                                    image = img_elem['src']
                                    if image and not image.startswith('http'):
                                        image = f"https://bluepharmkorea.co.kr{image}"
                            except Exception as e:
                                self.logger.debug(f"블루팜코리아 이미지 추출 실패: {e}")
                            
                            if name and price > 0:
                                results.append({
                                    'name': name,
                                    'price': price,
                                    'site': '블루팜코리아',
                                    'image': image
                                })
                    except Exception as e:
                        self.logger.debug(f"블루팜코리아 상품 파싱 실패: {e}")
                        continue
                        
            except Exception as e:
                self.logger.warning(f"블루팜코리아 검색 중 오류: {e}")
                
        except Exception as e:
            self.logger.error(f"블루팜코리아 검색 실패: {e}")
            
        return results
    
    def _search_denall_parallel(self, driver, material_name, username, password):
        """덴올 병렬 검색 (최적화된 버전)"""
        results = []
        try:
            # 메인 페이지로 직접 이동
            driver.get("https://www.denall.com")
            time.sleep(2)
            
            # 로그인 시도 (새 창 방식)
            if username and password:
                try:
                    # 덴올의 실제 로그인 버튼 찾기 (loginMembers 함수 호출)
                    login_buttons = driver.find_elements(By.CSS_SELECTOR, "li.login[onclick*='loginMembers'], a[onclick*='loginMembers'], button[onclick*='loginMembers']")
                    
                    if not login_buttons:
                        # 대체 로그인 버튼 찾기
                        login_buttons = driver.find_elements(By.CSS_SELECTOR, "a[href*='login'], button[class*='login'], input[value*='로그인'], a[href*='member']")
                    
                    for button in login_buttons:
                        if button.is_displayed():
                            driver.execute_script("arguments[0].click();", button)
                            time.sleep(3)
                            break
                    
                    # 새 창이 열렸는지 확인하고 전환
                    if len(driver.window_handles) > 1:
                        # 새 창으로 전환
                        driver.switch_to.window(driver.window_handles[-1])
                        time.sleep(2)
                    
                    # 로그인 폼 입력
                    username_field = driver.find_element(By.CSS_SELECTOR, "input[name='id'], input[name='user_id'], input[name='username'], input[name='login_id']")
                    password_field = driver.find_element(By.CSS_SELECTOR, "input[name='pw'], input[name='password'], input[type='password'], input[name='login_password']")
                    
                    username_field.clear()
                    username_field.send_keys(username)
                    password_field.clear()
                    password_field.send_keys(password)
                    
                    # 로그인 제출
                    submit_buttons = driver.find_elements(By.CSS_SELECTOR, "input[type='submit'], button[type='submit']")
                    for button in submit_buttons:
                        if button.is_displayed():
                            driver.execute_script("arguments[0].click();", button)
                            time.sleep(3)
                            break
                    
                    # 로그인 후 원래 창으로 돌아가기
                    if len(driver.window_handles) > 1:
                        driver.close()  # 로그인 창 닫기
                        driver.switch_to.window(driver.window_handles[0])  # 원래 창으로 전환
                        time.sleep(2)
                        
                        # 로그인 후 검색 가능한 페이지로 이동 시도
                        try:
                            # 덴올 메인 페이지로 다시 이동
                            driver.get("https://www.denall.com")
                            time.sleep(3)
                        except:
                            pass
                            
                except Exception as e:
                    self.logger.warning(f"덴올 로그인 실패: {e}")
            
            # 검색 실행 (덴올의 실제 검색창 구조 사용)
            try:
                # 검색창이 나타날 때까지 대기
                max_attempts = 5
                search_box = None
                
                for attempt in range(max_attempts):
                    try:
                        # 덴올의 실제 검색창 선택자 사용
                        search_box = driver.find_element(By.CSS_SELECTOR, "input[name='search_word']")
                        if search_box.is_displayed() and search_box.is_enabled():
                            break
                    except:
                        time.sleep(2)
                        continue
                
                if search_box:
                    search_box.clear()
                    search_box.send_keys(material_name)
                    
                    # Enter 키로 검색 실행 (덴올의 onkeyup 이벤트 활용)
                    from selenium.webdriver.common.keys import Keys
                    search_box.send_keys(Keys.RETURN)
                    time.sleep(3)
                else:
                    # 검색창을 찾을 수 없으면 직접 검색 URL로 이동 시도
                    search_url = f"https://www.denall.com/search?keyword={material_name}"
                    driver.get(search_url)
                    time.sleep(3)
                
                # 결과 파싱
                soup = BeautifulSoup(driver.page_source, 'html.parser')
                
                # 덴올 실제 상품 컨테이너 선택자
                products = soup.select('[class*="product"]') or soup.select('[class*="item"]') or soup.select('div[class*="goods"]')
                
                for product in products[:10]:
                    try:
                        # 덴올 실제 구조에 맞는 선택자
                        name_elem = product.select_one('[class*="name"]') or product.select_one('h3') or product.select_one('h4') or product.select_one('a')
                        price_elem = product.select_one('[class*="price"]') or product.select_one('[class*="cost"]') or product.select_one('strong') or product.select_one('em')
                        
                        if name_elem and price_elem:
                            name = name_elem.get_text(strip=True)
                            price_text = price_elem.get_text(strip=True)
                            price = self._extract_price(price_text)
                            
                            if name and price > 0:
                                results.append({
                                    'name': name,
                                    'price': price,
                                    'site': '덴올'
                                })
                    except Exception as e:
                        self.logger.debug(f"덴올 상품 파싱 실패: {e}")
                        continue
                        
            except Exception as e:
                self.logger.warning(f"덴올 검색 중 오류: {e}")
                
        except Exception as e:
            self.logger.error(f"덴올 검색 실패: {e}")
            
        return results
    
    def _search_medicommall_parallel(self, driver, material_name, username, password):
        """메디컴몰 병렬 검색 (로그인 지원 버전)"""
        results = []
        try:
            # 메인 페이지로 직접 이동
            driver.get("https://www.medicommall.co.kr")
            time.sleep(2)
            
            # 로그인 시도 (자격 증명이 있는 경우)
            if username and password:
                try:
                    # 로그인 링크 찾기 및 클릭
                    login_link = driver.find_element(By.CSS_SELECTOR, "a[href*='login']")
                    login_link.click()
                    time.sleep(2)
                    
                    # 로그인 폼 입력 (실제 구조 기반)
                    username_field = driver.find_element(By.CSS_SELECTOR, "input[name='loginId']")
                    password_field = driver.find_element(By.CSS_SELECTOR, "input[name='loginPwd']")
                    
                    username_field.clear()
                    username_field.send_keys(username)
                    password_field.clear()
                    password_field.send_keys(password)
                    
                    # 로그인 버튼 클릭
                    login_btn = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
                    login_btn.click()
                    time.sleep(3)
                    
                    # 알림 처리
                    try:
                        alert = driver.switch_to.alert
                        alert_text = alert.text
                        alert.accept()
                        self.logger.warning(f"메디컴몰 로그인 알림: {alert_text}")
                        # 로그인 실패로 처리
                        return results
                    except:
                        # 알림이 없으면 로그인 성공
                        self.logger.info("메디컴몰 로그인 성공")
                    
                except Exception as e:
                    self.logger.warning(f"메디컴몰 로그인 실패: {e}")
            
            # 검색 실행
            try:
                search_box = driver.find_element(By.CSS_SELECTOR, "input[name='keyword']")
                search_box.clear()
                search_box.send_keys(material_name)
                
                search_btn = driver.find_element(By.CSS_SELECTOR, "input#btnSearchTop")
                search_btn.click()
                time.sleep(3)
                
                # 결과 파싱
                soup = BeautifulSoup(driver.page_source, 'html.parser')
                
                # 메디컴몰 실제 상품 컨테이너 선택자
                products = soup.select('div.item-display li')
                
                for product in products[:10]:
                    try:
                        name_elem = product.select_one('div.txt strong')
                        price = 0
                        price_text = None
                        # 여러 대안 선택자 시도
                        selectors = [
                            'div.price span.cost strong',
                            'div.price strong',
                            'div.price',
                            'span.cost strong',
                            'span.cost',
                            'div.price span',
                            'div.price em',
                            'div.price b'
                        ]
                        for sel in selectors:
                            elem = product.select_one(sel)
                            if elem:
                                price_text = elem.get_text(strip=True)
                                if price_text and any(x in price_text for x in ['원', '0','1','2','3','4','5','6','7','8','9']):
                                    break
                        if price_text:
                            import re
                            m = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
                            if m:
                                price = int(m.group().replace(',', ''))
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name:
                                results.append({
                                    'name': name,
                                    'price': price,
                                    'site': '메디컴몰'
                                })
                        if price == 0:
                            self.logger.warning(f"메디컴몰 가격 0원 상품 HTML: {product.prettify()}")
                    except Exception as e:
                        self.logger.debug(f"메디컴몰 상품 파싱 실패: {e}")
                        continue
                        
            except Exception as e:
                self.logger.warning(f"메디컴몰 검색 중 오류: {e}")
                
        except Exception as e:
            self.logger.error(f"메디컴몰 검색 실패: {e}")
            
        return results
    
    def _extract_price(self, price_text):
        """가격 추출 (기존 메서드와 동일)"""
        try:
            # 숫자만 추출
            price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
            if price_match:
                return int(price_match.group().replace(',', ''))
            return 0
        except:
            return 0
    
    def close_all_drivers(self):
        """모든 WebDriver 종료"""
        for thread_id, driver in self.drivers.items():
            try:
                driver.quit()
                self.logger.info(f"스레드 {thread_id} WebDriver 종료")
            except:
                pass
        self.drivers.clear()
        self.driver_locks.clear()

# 사용 예시
def test_parallel_search():
    """병렬 검색 테스트"""
    # 사이트 정보 설정
    sites = [
        {
            'name': '블루팜코리아',
            'url': 'https://bluepharmkorea.co.kr/',
            'username': 'songynjn',
            'password': 'Song@1009'
        },
        {
            'name': '이덴트',
            'url': 'https://www.edent.co.kr/',
            'username': '',
            'password': ''
        },
        {
            'name': 'DV몰',
            'url': 'https://www.dvmall.co.kr/',
            'username': '',
            'password': ''
        }
    ]
    
    # 병렬 스크래퍼 생성
    scraper = ParallelDentalScraper(max_workers=3, headless=False)
    
    try:
        # 병렬 검색 실행
        start_time = time.time()
        results = scraper.search_materials_parallel(sites, "마스크")
        end_time = time.time()
        
        print(f"검색 완료: {len(results)}개 결과")
        print(f"소요 시간: {end_time - start_time:.2f}초")
        
        for result in results:
            print(f"{result['site']}: {result['name']} - {result['price']:,}원")
            
    finally:
        scraper.close_all_drivers()

if __name__ == "__main__":
    test_parallel_search() 