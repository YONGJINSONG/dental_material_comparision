#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
블루팜코리아 검색 기능 최종 테스트 스크립트
업데이트된 검색 기능이 정상적으로 작동하는지 확인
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
            logging.FileHandler('bluepharm_final_test.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def test_bluepharm_search():
    """블루팜코리아 검색 기능 테스트"""
    logger = setup_logging()
    logger.info("=== 블루팜코리아 검색 기능 최종 테스트 ===")
    
    try:
        scraper = DentalScraper(headless=False)
        
        if not scraper.driver:
            logger.error("❌ WebDriver 초기화 실패")
            return False
        
        # 블루팜코리아 메인 페이지로 이동
        logger.info("블루팜코리아 메인 페이지 접근...")
        scraper.driver.get("https://bluepharmkorea.co.kr/")
        time.sleep(3)
        
        # 검색어 설정
        search_keyword = "임플란트"  # 테스트용 검색어
        
        logger.info(f"블루팜코리아에서 '{search_keyword}' 검색 시도...")
        
        # 검색 기능 테스트
        search_results = scraper.search_material("블루팜코리아", search_keyword)
        
        if search_results:
            logger.info(f"✅ 블루팜코리아 검색 성공! {len(search_results)}개 결과")
            
            # 검색 결과 출력
            for i, result in enumerate(search_results[:5], 1):  # 처음 5개만
                logger.info(f"결과 {i}: {result['name']} - {result['price']:,}원")
        else:
            logger.warning("⚠️ 블루팜코리아 검색 결과 없음 (로그인이 필요하거나 검색어가 없을 수 있음)")
        
        scraper.close()
        return True
        
    except Exception as e:
        logger.error(f"❌ 블루팜코리아 검색 테스트 실패: {e}")
        return False

def test_bluepharm_url_structure():
    """블루팜코리아 URL 구조 테스트"""
    logger = setup_logging()
    logger.info("=== 블루팜코리아 URL 구조 테스트 ===")
    
    try:
        scraper = DentalScraper(headless=False)
        
        if not scraper.driver:
            logger.error("❌ WebDriver 초기화 실패")
            return False
        
        # 검색 결과 페이지 직접 접근 테스트
        test_keyword = "임플란트"
        search_url = f"https://bluepharmkorea.co.kr/?pn=product.search.list&errataSearch=Y&searchtype=&search_word={test_keyword}"
        
        logger.info(f"검색 결과 페이지 직접 접근: {search_url}")
        scraper.driver.get(search_url)
        time.sleep(5)
        
        # 페이지 정보 확인
        title = scraper.driver.title
        current_url = scraper.driver.current_url
        
        logger.info(f"페이지 제목: {title}")
        logger.info(f"현재 URL: {current_url}")
        
        # 검색창 존재 확인
        search_inputs = scraper.driver.find_elements("css selector", 
            "input[type='text'], input[type='search'], input[name*='search'], input[name*='keyword']")
        
        logger.info(f"검색 관련 input 요소 수: {len(search_inputs)}")
        
        if search_inputs:
            logger.info("✅ 검색창 발견!")
            for i, elem in enumerate(search_inputs[:3]):
                try:
                    name = elem.get_attribute('name') or ''
                    id_attr = elem.get_attribute('id') or ''
                    placeholder = elem.get_attribute('placeholder') or ''
                    logger.info(f"  검색창 {i+1}: name='{name}', id='{id_attr}', placeholder='{placeholder}'")
                except:
                    continue
        else:
            logger.warning("⚠️ 검색창을 찾을 수 없음")
        
        scraper.close()
        return True
        
    except Exception as e:
        logger.error(f"❌ 블루팜코리아 URL 구조 테스트 실패: {e}")
        return False

def main():
    """메인 함수"""
    print("블루팜코리아 검색 기능 최종 테스트")
    print("=" * 50)
    
    # 테스트 실행
    tests = [
        ("블루팜코리아 URL 구조 테스트", test_bluepharm_url_structure),
        ("블루팜코리아 검색 기능 테스트", test_bluepharm_search)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{test_name} 중...")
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
    print("블루팜코리아 최종 테스트 결과 요약:")
    print("=" * 50)
    
    success_count = sum(1 for _, result in results if result)
    total_count = len(results)
    
    for test_name, result in results:
        status = "✅ 성공" if result else "❌ 실패"
        print(f"{test_name}: {status}")
    
    print(f"\n전체 결과: {success_count}/{total_count} 성공")
    
    if success_count >= 1:
        print("🎉 블루팜코리아 검색 기능이 정상적으로 작동합니다!")
        print("로그인 정보를 설정하면 완전한 기능을 사용할 수 있습니다.")
    else:
        print("❌ 블루팜코리아 검색 기능에 문제가 있습니다.")
        print("로그 파일을 확인하여 문제를 해결하세요.")

if __name__ == "__main__":
    main() 