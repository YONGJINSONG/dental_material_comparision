#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
이덴트 사이트 로그인 및 제품 가격 추출 예제
"""

from scraper import DentalScraper
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import logging

def example_edent_login_and_extraction():
    """이덴트 로그인 및 제품 가격 추출 예제"""
    
    # 로깅 설정
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    logger = logging.getLogger(__name__)
    
    # 스크래퍼 초기화 (headless=False로 설정하여 브라우저 창 표시)
    scraper = DentalScraper(headless=False)
    
    try:
        # 방법 1: 기존 스크래퍼의 로그인 기능 사용
        logger.info("=== 방법 1: 기존 스크래퍼 로그인 기능 사용 ===")
        
        # 이덴트 로그인
        username = "YOUR_ID"  # 실제 아이디로 변경
        password = "YOUR_PASSWORD"  # 실제 비밀번호로 변경
        
        login_success = scraper.login_to_site(
            site_name="이덴트",
            url="https://www.edent.co.kr",
            username=username,
            password=password
        )
        
        if login_success:
            logger.info("이덴트 로그인 성공!")
            
            # 제품 페이지에서 가격 추출
            product_url = "https://www.edent.co.kr/shop/item.php?pd_idx=XXXXX"  # 실제 제품 URL로 변경
            price = scraper.extract_price_from_product_page("이덴트", product_url)
            
            if price:
                logger.info(f"제품 가격: {price:,}원")
            else:
                logger.warning("가격을 찾을 수 없습니다.")
        else:
            logger.error("이덴트 로그인 실패")
        
        # 방법 2: 직접 Selenium 코드 사용 (원본 코드와 유사)
        logger.info("\n=== 방법 2: 직접 Selenium 코드 사용 ===")
        
        if scraper.driver:
            # 직접 로그인 페이지로 이동
            scraper.driver.get("https://www.edent.co.kr/member/login.php")
            time.sleep(3)
            
            # 팝업 및 모달 처리
            scraper._handle_popups_and_modals()
            
            # 로그인 폼 입력
            try:
                # 사용자 ID 입력
                userid_field = scraper.driver.find_element(By.ID, "userid")
                userid_field.send_keys(username)
                logger.info("사용자 ID 입력 완료")
                
                # 비밀번호 입력
                password_field = scraper.driver.find_element(By.ID, "passwd")
                password_field.send_keys(password)
                logger.info("비밀번호 입력 완료")
                
                # 로그인 버튼 클릭
                login_btn = scraper.driver.find_element(By.ID, "loginBtn")
                login_btn.click()
                logger.info("로그인 버튼 클릭 완료")
                
                # 로그인 후 대기
                time.sleep(5)
                
                # 로그인 성공 확인
                if scraper.check_login_status():
                    logger.info("직접 로그인 성공!")
                    
                    # 제품 페이지로 이동 및 가격 추출
                    scraper.driver.get(product_url)
                    time.sleep(3)
                    
                    # 다양한 가격 선택자 시도
                    price_selectors = [
                        ".price-class",  # 원본 코드의 선택자
                        ".price", ".cost", ".amount", ".money", ".won",
                        "span.price", "div.price", "strong.price", "em.price",
                        ".product-price", ".item-price", ".goods-price",
                        "[class*='price']", "[class*='cost']", "[class*='amount']"
                    ]
                    
                    price_found = False
                    for selector in price_selectors:
                        try:
                            price_element = scraper.driver.find_element(By.CSS_SELECTOR, selector)
                            if price_element.is_displayed():
                                price_text = price_element.text.strip()
                                if price_text and any(char.isdigit() for char in price_text):
                                    price = scraper._extract_price(price_text)
                                    if price:
                                        logger.info(f"직접 가격 추출 성공: {price:,}원 (선택자: {selector})")
                                        price_found = True
                                        break
                        except:
                            continue
                    
                    if not price_found:
                        logger.warning("직접 가격 추출 실패")
                else:
                    logger.error("직접 로그인 실패")
                    
            except Exception as e:
                logger.error(f"직접 로그인 중 오류: {e}")
        
    except Exception as e:
        logger.error(f"예제 실행 중 오류: {e}")
    
    finally:
        # 브라우저 종료
        scraper.close()
        logger.info("브라우저 종료")

def example_search_and_extract():
    """검색 후 제품 가격 추출 예제"""
    
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    logger = logging.getLogger(__name__)
    
    scraper = DentalScraper(headless=False)
    
    try:
        # 이덴트 로그인
        username = "YOUR_ID"  # 실제 아이디로 변경
        password = "YOUR_PASSWORD"  # 실제 비밀번호로 변경
        
        login_success = scraper.login_to_site(
            site_name="이덴트",
            url="https://www.edent.co.kr",
            username=username,
            password=password
        )
        
        if login_success:
            logger.info("이덴트 로그인 성공!")
            
            # 재료 검색
            material_name = "임플란트"  # 검색할 재료명
            search_results = scraper.search_material("이덴트", material_name)
            
            if search_results:
                logger.info(f"검색 결과: {len(search_results)}개")
                
                # 첫 번째 제품의 상세 정보 확인
                first_product = search_results[0]
                logger.info(f"첫 번째 제품: {first_product['name']} - {first_product['price']:,}원")
                
                # 제품 상세 페이지에서 가격 재확인 (URL이 있는 경우)
                # 실제로는 검색 결과에서 제품 URL을 추출해야 함
                # 여기서는 예시로만 표시
                logger.info("제품 상세 페이지 가격 추출 기능을 사용하려면 제품 URL이 필요합니다.")
            else:
                logger.warning("검색 결과가 없습니다.")
        else:
            logger.error("이덴트 로그인 실패")
    
    except Exception as e:
        logger.error(f"검색 예제 실행 중 오류: {e}")
    
    finally:
        scraper.close()

if __name__ == "__main__":
    print("이덴트 로그인 및 가격 추출 예제")
    print("=" * 50)
    
    # 실제 사용 시 아래 주석을 해제하고 실행
    # example_edent_login_and_extraction()
    # example_search_and_extract()
    
    print("\n사용 방법:")
    print("1. username과 password를 실제 값으로 변경")
    print("2. product_url을 실제 제품 URL로 변경")
    print("3. 원하는 함수의 주석을 해제하고 실행")
    print("\n주의사항:")
    print("- 실제 계정 정보를 사용하기 전에 테스트 계정으로 먼저 시도하세요")
    print("- 웹사이트의 이용약관을 준수하세요")
    print("- 과도한 요청을 피하여 서버에 부하를 주지 마세요") 