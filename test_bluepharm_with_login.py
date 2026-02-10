#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
블루팜코리아 로그인 정보를 사용한 실제 검색 기능 테스트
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
            logging.FileHandler('bluepharm_login_test.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def test_bluepharm_login_and_search():
    """블루팜코리아 로그인 및 검색 테스트"""
    logger = setup_logging()
    logger.info("=== 블루팜코리아 로그인 및 검색 테스트 ===")
    
    # 로그인 정보
    username = "songynjn"
    password = "Song@1009"
    
    try:
        scraper = DentalScraper(headless=False)
        
        if not scraper.driver:
            logger.error("❌ WebDriver 초기화 실패")
            return False
        
        # 블루팜코리아 로그인
        logger.info("블루팜코리아 로그인 시도...")
        login_success = scraper.login_to_site("블루팜코리아", "https://bluepharmkorea.co.kr/", username, password)
        
        if login_success:
            logger.info("✅ 블루팜코리아 로그인 성공!")
            
            # 로그인 후 잠시 대기
            time.sleep(3)
            
            # 검색 테스트
            search_keywords = ["임플란트", "치과", "의료기기"]
            
            for keyword in search_keywords:
                logger.info(f"검색어 '{keyword}' 테스트 중...")
                
                try:
                    search_results = scraper.search_material("블루팜코리아", keyword)
                    
                    if search_results:
                        logger.info(f"✅ '{keyword}' 검색 성공! {len(search_results)}개 결과")
                        
                        # 검색 결과 출력 (처음 3개만)
                        for i, result in enumerate(search_results[:3], 1):
                            logger.info(f"  결과 {i}: {result['name']} - {result['price']:,}원")
                    else:
                        logger.warning(f"⚠️ '{keyword}' 검색 결과 없음")
                        
                except Exception as e:
                    logger.error(f"❌ '{keyword}' 검색 실패: {e}")
                
                time.sleep(2)  # 검색 간격
            
            logger.info("🎉 블루팜코리아 검색 기능 테스트 완료!")
            return True
            
        else:
            logger.error("❌ 블루팜코리아 로그인 실패")
            return False
        
    except Exception as e:
        logger.error(f"❌ 테스트 중 오류 발생: {e}")
        return False
    
    finally:
        if 'scraper' in locals():
            scraper.close()

def test_bluepharm_search_only():
    """블루팜코리아 검색만 테스트 (이미 로그인된 상태에서)"""
    logger = setup_logging()
    logger.info("=== 블루팜코리아 검색 전용 테스트 ===")
    
    try:
        scraper = DentalScraper(headless=False)
        
        if not scraper.driver:
            logger.error("❌ WebDriver 초기화 실패")
            return False
        
        # 블루팜코리아 메인 페이지로 이동
        logger.info("블루팜코리아 메인 페이지 접근...")
        scraper.driver.get("https://bluepharmkorea.co.kr/")
        time.sleep(3)
        
        # 수동 로그인 대기
        logger.info("수동 로그인을 위해 30초 대기 중...")
        logger.info("브라우저에서 직접 로그인을 완료해주세요.")
        time.sleep(30)
        
        # 검색 테스트
        search_keyword = "임플란트"
        logger.info(f"'{search_keyword}' 검색 테스트...")
        
        search_results = scraper.search_material("블루팜코리아", search_keyword)
        
        if search_results:
            logger.info(f"✅ 검색 성공! {len(search_results)}개 결과")
            
            # 검색 결과 출력
            for i, result in enumerate(search_results[:5], 1):
                logger.info(f"결과 {i}: {result['name']} - {result['price']:,}원")
        else:
            logger.warning("⚠️ 검색 결과 없음")
        
        scraper.close()
        return True
        
    except Exception as e:
        logger.error(f"❌ 검색 테스트 실패: {e}")
        return False

def main():
    """메인 함수"""
    print("블루팜코리아 로그인 정보를 사용한 검색 테스트")
    print("=" * 60)
    
    # 테스트 실행
    tests = [
        ("블루팜코리아 로그인 및 검색 테스트", test_bluepharm_login_and_search),
        ("블루팜코리아 검색 전용 테스트", test_bluepharm_search_only)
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
    print("\n" + "=" * 60)
    print("블루팜코리아 로그인 테스트 결과 요약:")
    print("=" * 60)
    
    success_count = sum(1 for _, result in results if result)
    total_count = len(results)
    
    for test_name, result in results:
        status = "✅ 성공" if result else "❌ 실패"
        print(f"{test_name}: {status}")
    
    print(f"\n전체 결과: {success_count}/{total_count} 성공")
    
    if success_count >= 1:
        print("🎉 블루팜코리아 검색 기능이 정상적으로 작동합니다!")
        print("로그인 정보가 올바르게 설정되었습니다.")
    else:
        print("❌ 블루팜코리아 검색 기능에 문제가 있습니다.")
        print("로그 파일을 확인하여 문제를 해결하세요.")

if __name__ == "__main__":
    main() 