#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
빠른 스크래퍼 테스트 스크립트
개선된 WebDriver 설정으로 스크래퍼가 정상 작동하는지 확인합니다.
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
            logging.FileHandler('quick_test.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def test_scraper_initialization():
    """스크래퍼 초기화 테스트"""
    logger = setup_logging()
    logger.info("=== 스크래퍼 초기화 테스트 시작 ===")
    
    try:
        # 스크래퍼 초기화 (브라우저 창 표시)
        scraper = DentalScraper(headless=False)
        
        if scraper.driver:
            logger.info("✅ 스크래퍼 초기화 성공")
            
            # 간단한 웹사이트 접근 테스트
            logger.info("웹사이트 접근 테스트...")
            scraper.driver.get("https://www.google.com")
            time.sleep(2)
            
            title = scraper.driver.title
            logger.info(f"페이지 제목: {title}")
            
            scraper.close()
            logger.info("✅ 스크래퍼 종료 성공")
            return True
        else:
            logger.error("❌ 스크래퍼 초기화 실패")
            return False
            
    except Exception as e:
        logger.error(f"❌ 스크래퍼 테스트 중 오류: {e}")
        return False

def test_edent_access():
    """이덴트 사이트 접근 테스트"""
    logger = setup_logging()
    logger.info("=== 이덴트 사이트 접근 테스트 시작 ===")
    
    try:
        scraper = DentalScraper(headless=False)
        
        if not scraper.driver:
            logger.error("❌ WebDriver 초기화 실패")
            return False
        
        # 이덴트 메인 페이지 접근
        logger.info("이덴트 메인 페이지 접근...")
        scraper.driver.get("https://www.edent.co.kr")
        time.sleep(3)
        
        title = scraper.driver.title
        current_url = scraper.driver.current_url
        
        logger.info(f"✅ 이덴트 메인 페이지 접근 성공")
        logger.info(f"페이지 제목: {title}")
        logger.info(f"현재 URL: {current_url}")
        
        # 로그인 페이지 접근
        logger.info("로그인 페이지 접근...")
        scraper.driver.get("https://www.edent.co.kr/member/login.php")
        time.sleep(3)
        
        login_title = scraper.driver.title
        login_url = scraper.driver.current_url
        
        logger.info(f"✅ 로그인 페이지 접근 성공")
        logger.info(f"로그인 페이지 제목: {login_title}")
        logger.info(f"로그인 페이지 URL: {login_url}")
        
        # 로그인 폼 요소 확인
        try:
            userid_field = scraper.driver.find_element("id", "userid")
            password_field = scraper.driver.find_element("id", "passwd")
            login_btn = scraper.driver.find_element("id", "loginBtn")
            
            logger.info("✅ 로그인 폼 요소 확인 성공")
            logger.info(f"사용자 ID 필드: {userid_field.is_displayed()}")
            logger.info(f"비밀번호 필드: {password_field.is_displayed()}")
            logger.info(f"로그인 버튼: {login_btn.is_displayed()}")
            
        except Exception as e:
            logger.warning(f"로그인 폼 요소 확인 실패: {e}")
        
        scraper.close()
        return True
        
    except Exception as e:
        logger.error(f"❌ 이덴트 사이트 접근 테스트 실패: {e}")
        return False

def test_price_extraction():
    """가격 추출 기능 테스트"""
    logger = setup_logging()
    logger.info("=== 가격 추출 기능 테스트 시작 ===")
    
    try:
        scraper = DentalScraper(headless=False)
        
        if not scraper.driver:
            logger.error("❌ WebDriver 초기화 실패")
            return False
        
        # 테스트용 가격 텍스트들
        test_prices = [
            "15,000원",
            "₩25,000",
            "30,000원",
            "가격: 45,000원",
            "Price: 50,000원",
            "100,000원",
            "150,000원",
            "200,000원"
        ]
        
        logger.info("가격 추출 테스트...")
        for price_text in test_prices:
            extracted_price = scraper._extract_price(price_text)
            if extracted_price:
                logger.info(f"✅ '{price_text}' → {extracted_price:,}원")
            else:
                logger.warning(f"❌ '{price_text}' → 추출 실패")
        
        scraper.close()
        return True
        
    except Exception as e:
        logger.error(f"❌ 가격 추출 테스트 실패: {e}")
        return False

def main():
    """메인 함수"""
    print("빠른 스크래퍼 테스트")
    print("=" * 50)
    
    # 테스트 실행
    tests = [
        ("스크래퍼 초기화", test_scraper_initialization),
        ("이덴트 사이트 접근", test_edent_access),
        ("가격 추출 기능", test_price_extraction)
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
    print("테스트 결과 요약:")
    print("=" * 50)
    
    success_count = sum(1 for _, result in results if result)
    total_count = len(results)
    
    for test_name, result in results:
        status = "✅ 성공" if result else "❌ 실패"
        print(f"{test_name}: {status}")
    
    print(f"\n전체 결과: {success_count}/{total_count} 성공")
    
    if success_count == total_count:
        print("🎉 모든 테스트가 성공했습니다!")
        print("스크래퍼를 안전하게 사용할 수 있습니다.")
    else:
        print("⚠️ 일부 테스트가 실패했습니다.")
        print("로그 파일을 확인하여 문제를 해결하세요.")

if __name__ == "__main__":
    main() 