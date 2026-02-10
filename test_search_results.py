#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
개별 사이트 검색 결과 테스트
"""

import time
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from bs4 import BeautifulSoup
import re

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_site_search(site_name, url, search_keyword="마스크"):
    """개별 사이트 검색 테스트"""
    logger.info(f"=== {site_name} 검색 테스트 시작 ===")
    
    # WebDriver 설정
    edge_options = Options()
    edge_options.add_argument("--headless")
    edge_options.add_argument("--no-sandbox")
    edge_options.add_argument("--disable-dev-shm-usage")
    edge_options.add_argument("--disable-gpu")
    edge_options.add_argument("--window-size=1920,1080")
    
    driver = webdriver.Edge(options=edge_options)
    
    try:
        # 사이트 접속
        logger.info(f"{site_name} 접속: {url}")
        driver.get(url)
        time.sleep(3)
        
        # 사이트별 검색 실행
        if site_name == "이덴트":
            search_box = driver.find_element(By.CSS_SELECTOR, "input[name='top_stx']")
            search_box.clear()
            search_box.send_keys(search_keyword)
            search_btn = driver.find_element(By.CSS_SELECTOR, "img[src='/images/btn_sch_down.gif']")
            search_btn.click()
            
        elif site_name == "DV몰":
            search_box = driver.find_element(By.CSS_SELECTOR, "input[name='searchWord']")
            search_box.clear()
            search_box.send_keys(search_keyword)
            search_btn = driver.find_element(By.CSS_SELECTOR, "img[src='/Assets/img/ico/search-red.png']")
            driver.execute_script("arguments[0].click();", search_btn)
            
        elif site_name == "덴올":
            search_box = driver.find_element(By.CSS_SELECTOR, "input[name='keyword']")
            search_box.clear()
            search_box.send_keys(search_keyword)
            # Enter 키로 검색
            from selenium.webdriver.common.keys import Keys
            search_box.send_keys(Keys.RETURN)
            
        elif site_name == "메디컴몰":
            search_box = driver.find_element(By.CSS_SELECTOR, "input[name='keyword']")
            search_box.clear()
            search_box.send_keys(search_keyword)
            search_btn = driver.find_element(By.CSS_SELECTOR, "input#btnSearchTop")
            search_btn.click()
            
        elif site_name == "블루팜코리아":
            # 로그인 시도
            try:
                login_button = None
                buttons = driver.find_elements(By.TAG_NAME, "button")
                for button in buttons:
                    if button.text.strip() == "로그인" and button.is_displayed():
                        login_button = button
                        break
                
                if login_button:
                    login_button.click()
                    time.sleep(2)
                    
                    username_field = driver.find_element(By.CSS_SELECTOR, "input[name='login_id']")
                    password_field = driver.find_element(By.CSS_SELECTOR, "input[name='login_password']")
                    
                    username_field.clear()
                    username_field.send_keys("songynjn")
                    password_field.clear()
                    password_field.send_keys("Song@1009")
                    
                    submit_buttons = driver.find_elements(By.TAG_NAME, "button")
                    for button in submit_buttons:
                        if button.text.strip() == "로그인":
                            button.click()
                            time.sleep(3)
                            break
            except Exception as e:
                logger.warning(f"블루팜코리아 로그인 실패: {e}")
            
            # 검색 페이지로 직접 이동
            search_url = f"https://bluepharmkorea.co.kr/search?search_word={search_keyword}"
            driver.get(search_url)
        
        time.sleep(5)  # 검색 결과 로딩 대기
        
        # 검색 결과 페이지 분석
        logger.info(f"검색 후 URL: {driver.current_url}")
        logger.info(f"검색 후 제목: {driver.title}")
        
        page_source = driver.page_source
        logger.info(f"페이지 소스 길이: {len(page_source)}")
        
        # 페이지 소스 저장 (디버깅용)
        with open(f"{site_name}_search_results.html", "w", encoding="utf-8") as f:
            f.write(page_source)
        logger.info(f"페이지 소스 저장: {site_name}_search_results.html")
        
        # 상품 파싱 테스트
        soup = BeautifulSoup(page_source, 'html.parser')
        
        # 다양한 상품 컨테이너 선택자 시도
        container_selectors = [
            'div.product-item', 'div.item', 'li.product', 'div.goods',
            'div.prd_item', 'div.item_box', 'div.product', '[class*="item"]',
            '[class*="product"]', '[class*="goods"]'
        ]
        
        products = []
        for selector in container_selectors:
            try:
                if '.' in selector:
                    class_name = selector.split('.')[1]
                    products = soup.find_all('div', class_=class_name)
                else:
                    products = soup.select(selector)
                
                if products:
                    logger.info(f"상품 컨테이너 발견: {selector} - {len(products)}개")
                    break
            except:
                continue
        
        if not products:
            logger.warning(f"{site_name}: 상품 컨테이너를 찾을 수 없음")
            return 0
        
        # 상품 정보 파싱
        results = []
        for i, product in enumerate(products[:5]):  # 처음 5개만
            try:
                # 다양한 상품명 선택자 시도
                name_elem = None
                name_selectors = ['h3.product-name', 'h3.name', 'h4.name', 'span.name', 'a.name', 'div.name', 'h3', 'h4']
                for selector in name_selectors:
                    name_elem = product.select_one(selector)
                    if name_elem:
                        break
                
                # 다양한 가격 선택자 시도
                price_elem = None
                price_selectors = ['span.price', 'span.cost', 'div.price', 'strong.price', 'em.price', '.price', '.cost']
                for selector in price_selectors:
                    price_elem = product.select_one(selector)
                    if price_elem:
                        break
                
                if name_elem and price_elem:
                    name = name_elem.get_text(strip=True)
                    price_text = price_elem.get_text(strip=True)
                    
                    # 가격 추출
                    price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
                    price = int(price_match.group().replace(',', '')) if price_match else 0
                    
                    if name and price > 0:
                        results.append({
                            'name': name,
                            'price': price,
                            'site': site_name
                        })
                        logger.info(f"상품 {i+1}: {name} - {price:,}원")
                    else:
                        logger.warning(f"상품 {i+1} 파싱 실패 - name: {name}, price: {price_text}")
                else:
                    logger.warning(f"상품 {i+1} 요소 찾기 실패 - name: {name_elem is not None}, price: {price_elem is not None}")
                    
            except Exception as e:
                logger.error(f"상품 {i+1} 파싱 오류: {e}")
                continue
        
        logger.info(f"{site_name} 검색 완료: {len(results)}개 결과")
        return len(results)
        
    except Exception as e:
        logger.error(f"{site_name} 검색 실패: {e}")
        return 0
        
    finally:
        driver.quit()

def main():
    """메인 테스트 함수"""
    sites = [
        ('이덴트', 'https://www.edent.co.kr'),
        ('DV몰', 'https://www.dvmall.co.kr'),
        ('덴올', 'https://www.denall.com'),
        ('메디컴몰', 'https://www.medicommall.co.kr'),
        ('블루팜코리아', 'https://bluepharmkorea.co.kr')
    ]
    
    total_results = 0
    for site_name, url in sites:
        results = test_site_search(site_name, url)
        total_results += results
        time.sleep(2)
    
    logger.info(f"=== 전체 테스트 결과 ===")
    logger.info(f"총 검색 결과: {total_results}개")

if __name__ == "__main__":
    main() 