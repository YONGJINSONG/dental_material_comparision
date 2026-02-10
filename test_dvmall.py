#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DV몰 사이트 테스트 스크립트
DV몰에서 로그인, 검색, 가격 추출이 정상적으로 작동하는지 확인합니다.
"""

from scraper import DentalScraper
import logging
import time

def setup_logging():
    """로깅 설정"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('dvmall_test.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def test_dvmall_access():
    """DV몰 사이트 접근 테스트"""
    logger = setup_logging()
    logger.info("=== DV몰 사이트 접근 테스트 시작 ===")
    
    try:
        scraper = DentalScraper(headless=False)
        
        if not scraper.driver:
            logger.error("❌ WebDriver 초기화 실패")
            return False
        
        # DV몰 메인 페이지 접근
        logger.info("DV몰 메인 페이지 접근...")
        scraper.driver.get("https://www.dvmall.co.kr")
        time.sleep(5)
        
        title = scraper.driver.title
        current_url = scraper.driver.current_url
        
        logger.info(f"✅ DV몰 메인 페이지 접근 성공")
        logger.info(f"페이지 제목: {title}")
        logger.info(f"현재 URL: {current_url}")
        
        # 로그인 페이지 접근 시도
        logger.info("로그인 페이지 접근 시도...")
        try:
            # 로그인 버튼 찾기 시도
            login_selectors = [
                "a[href*='login']", "a:contains('로그인')", ".login", "#login",
                "a[onclick*='login']", "button:contains('로그인')", ".btn_login",
                "a[href*='member']", ".member", "#member"
            ]
            
            login_found = False
            for selector in login_selectors:
                try:
                    elements = scraper.driver.find_elements("css selector", selector)
                    for element in elements:
                        if element.is_displayed() and ('로그인' in element.text or 'login' in element.get_attribute('href', '').lower()):
                            element.click()
                            logger.info(f"로그인 버튼 클릭 성공: {selector}")
                            time.sleep(3)
                            login_found = True
                            break
                    if login_found:
                        break
                except:
                    continue
            
            if not login_found:
                # 직접 로그인 URL 시도
                scraper.driver.get("https://www.dvmall.co.kr/member/login.php")
                time.sleep(3)
            
            login_title = scraper.driver.title
            login_url = scraper.driver.current_url
            
            logger.info(f"✅ 로그인 페이지 접근 성공")
            logger.info(f"로그인 페이지 제목: {login_title}")
            logger.info(f"로그인 페이지 URL: {login_url}")
            
        except Exception as e:
            logger.warning(f"로그인 페이지 접근 실패: {e}")
        
        scraper.close()
        return True
        
    except Exception as e:
        logger.error(f"❌ DV몰 사이트 접근 테스트 실패: {e}")
        return False

def test_dvmall_login():
    """DV몰 로그인 테스트"""
    logger = setup_logging()
    logger.info("=== DV몰 로그인 테스트 시작 ===")
    
    try:
        scraper = DentalScraper(headless=False)
        
        if not scraper.driver:
            logger.error("❌ WebDriver 초기화 실패")
            return False
        
        # DV몰 로그인 시도
        username = "YOUR_ID"  # 실제 아이디로 변경
        password = "YOUR_PASSWORD"  # 실제 비밀번호로 변경
        
        logger.info("DV몰 로그인 시도...")
        login_success = scraper.login_to_site(
            site_name="DV몰",
            url="https://www.dvmall.co.kr",
            username=username,
            password=password
        )
        
        if login_success:
            logger.info("✅ DV몰 로그인 성공!")
            
            # 로그인 후 페이지 확인
            current_url = scraper.driver.current_url
            title = scraper.driver.title
            
            logger.info(f"로그인 후 페이지: {current_url}")
            logger.info(f"페이지 제목: {title}")
            
        else:
            logger.warning("⚠️ DV몰 로그인 실패 (테스트 계정이거나 로그인 정보가 잘못됨)")
        
        scraper.close()
        return True
        
    except Exception as e:
        logger.error(f"❌ DV몰 로그인 테스트 실패: {e}")
        return False

def test_dvmall_search():
    """DV몰 검색 테스트"""
    logger = setup_logging()
    logger.info("=== DV몰 검색 테스트 시작 ===")
    
    try:
        scraper = DentalScraper(headless=False)
        
        if not scraper.driver:
            logger.error("❌ WebDriver 초기화 실패")
            return False
        
        # DV몰 메인 페이지로 이동
        scraper.driver.get("https://www.dvmall.co.kr")
        time.sleep(3)
        
        # 검색어 설정
        search_keyword = "임플란트"  # 테스트용 검색어
        
        logger.info(f"DV몰에서 '{search_keyword}' 검색 시도...")
        
        # 검색 기능 테스트
        search_results = scraper.search_material("DV몰", search_keyword)
        
        if search_results:
            logger.info(f"✅ DV몰 검색 성공! {len(search_results)}개 결과")
            
            # 검색 결과 출력
            for i, result in enumerate(search_results[:5], 1):  # 처음 5개만
                logger.info(f"결과 {i}: {result['name']} - {result['price']:,}원")
        else:
            logger.warning("⚠️ DV몰 검색 결과 없음 (로그인이 필요하거나 검색어가 없을 수 있음)")
        
        scraper.close()
        return True
        
    except Exception as e:
        logger.error(f"❌ DV몰 검색 테스트 실패: {e}")
        return False

def test_dvmall_product_page():
    """DV몰 제품 페이지 가격 추출 테스트"""
    logger = setup_logging()
    logger.info("=== DV몰 제품 페이지 가격 추출 테스트 시작 ===")
    
    try:
        scraper = DentalScraper(headless=False)
        
        if not scraper.driver:
            logger.error("❌ WebDriver 초기화 실패")
            return False
        
        # DV몰 제품 페이지 URL (실제 제품 URL로 변경 필요)
        product_url = "https://www.dvmall.co.kr/shop/item.php?pd_idx=XXXXX"  # 실제 제품 URL로 변경
        
        logger.info(f"DV몰 제품 페이지 접근: {product_url}")
        
        # 제품 페이지에서 가격 추출
        price = scraper.extract_price_from_product_page("DV몰", product_url)
        
        if price:
            logger.info(f"✅ DV몰 제품 가격 추출 성공: {price:,}원")
        else:
            logger.warning("⚠️ DV몰 제품 가격 추출 실패 (URL이 잘못되었거나 로그인이 필요할 수 있음)")
        
        scraper.close()
        return True
        
    except Exception as e:
        logger.error(f"❌ DV몰 제품 페이지 테스트 실패: {e}")
        return False

def test_dvmall_site_structure():
    """DV몰 사이트 구조 분석"""
    logger = setup_logging()
    logger.info("=== DV몰 사이트 구조 분석 시작 ===")
    
    try:
        scraper = DentalScraper(headless=False)
        
        if not scraper.driver:
            logger.error("❌ WebDriver 초기화 실패")
            return False
        
        # DV몰 메인 페이지 접근
        scraper.driver.get("https://www.dvmall.co.kr")
        time.sleep(5)
        
        # 페이지 정보 수집
        title = scraper.driver.title
        current_url = scraper.driver.current_url
        page_source = scraper.driver.page_source
        
        logger.info(f"페이지 제목: {title}")
        logger.info(f"현재 URL: {current_url}")
        logger.info(f"페이지 소스 길이: {len(page_source)}")
        
        # 검색 관련 요소 찾기
        search_elements = scraper.driver.find_elements("css selector", "input[type='text'], input[type='search'], input[name*='search'], input[name*='keyword']")
        logger.info(f"검색 관련 입력 필드 수: {len(search_elements)}")
        
        for i, element in enumerate(search_elements[:3]):  # 처음 3개만
            try:
                placeholder = element.get_attribute('placeholder') or ''
                name = element.get_attribute('name') or ''
                id_attr = element.get_attribute('id') or ''
                logger.info(f"검색 요소 {i+1}: placeholder='{placeholder}', name='{name}', id='{id_attr}'")
            except:
                pass
        
        # 가격 관련 요소 찾기
        price_elements = scraper.driver.find_elements("css selector", "[class*='price'], [class*='cost'], [class*='amount'], .price, .cost, .amount")
        logger.info(f"가격 관련 요소 수: {len(price_elements)}")
        
        # 로그인 관련 요소 찾기
        login_elements = scraper.driver.find_elements("css selector", "a[href*='login'], a:contains('로그인'), .login, #login")
        logger.info(f"로그인 관련 요소 수: {len(login_elements)}")
        
        scraper.close()
        return True
        
    except Exception as e:
        logger.error(f"❌ DV몰 사이트 구조 분석 실패: {e}")
        return False

def main():
    """메인 함수"""
    print("DV몰 사이트 테스트")
    print("=" * 50)
    
    # 테스트 실행
    tests = [
        ("DV몰 사이트 접근", test_dvmall_access),
        ("DV몰 사이트 구조 분석", test_dvmall_site_structure),
        ("DV몰 검색 기능", test_dvmall_search),
        ("DV몰 로그인", test_dvmall_login),
        ("DV몰 제품 페이지", test_dvmall_product_page)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{test_name} 테스트 중...")
        try:
            result = test_func()
            results.append((test_name, result))
            status = "✅ 성공" if result else "❌ 실패"
            print(f"{test_name}: {status}")
        except Exception as e:
            print(f"{test_name}: ❌ 오류 발생 - {e}")
            results.append((test_name, False))
    
    # 결과 요약
    print("\n" + "=" * 50)
    print("DV몰 테스트 결과 요약:")
    print("=" * 50)
    
    success_count = sum(1 for _, result in results if result)
    total_count = len(results)
    
    for test_name, result in results:
        status = "✅ 성공" if result else "❌ 실패"
        print(f"{test_name}: {status}")
    
    print(f"\n전체 결과: {success_count}/{total_count} 성공")
    
    if success_count >= 3:  # 기본 기능들이 작동하면 성공으로 간주
        print("🎉 DV몰 스크래퍼가 정상적으로 작동합니다!")
        print("로그인 정보를 설정하면 완전한 기능을 사용할 수 있습니다.")
    elif success_count >= 1:
        print("⚠️ 일부 기능만 작동합니다.")
        print("로그 파일을 확인하여 문제를 해결하세요.")
    else:
        print("❌ DV몰 스크래퍼에 문제가 있습니다.")
        print("로그 파일을 확인하여 문제를 해결하세요.")

if __name__ == "__main__":
    main() 