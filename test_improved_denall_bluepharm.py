#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올과 블루팜코리아 개선된 검색 기능 테스트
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
            logging.FileHandler('test_improved_denall_bluepharm.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def test_denall_improved():
    """덴올 개선된 검색 테스트"""
    logger = setup_logging()
    logger.info("=== 덴올 개선된 검색 테스트 ===")
    
    try:
        scraper = DentalScraper(headless=False)
        
        if not scraper.driver:
            logger.error("❌ WebDriver 초기화 실패")
            return False
        
        # 테스트 검색어들
        test_keywords = ["마스크", "글러브", "임플란트"]
        
        for keyword in test_keywords:
            logger.info(f"\n--- 덴올 '{keyword}' 검색 테스트 ---")
            
            # 덴올 검색 실행
            results = scraper.search_material("덴올", keyword)
            
            if results:
                logger.info(f"✅ 덴올 검색 성공! {len(results)}개 결과")
                
                # 검색 결과 출력
                for i, result in enumerate(results[:5], 1):  # 처음 5개만
                    note = f" ({result['note']})" if 'note' in result else ""
                    logger.info(f"결과 {i}: {result['name']} - {result['price']:,}원{note}")
            else:
                logger.warning(f"⚠️ 덴올 '{keyword}' 검색 결과 없음")
            
            time.sleep(2)
        
        scraper.close()
        return True
        
    except Exception as e:
        logger.error(f"❌ 덴올 개선된 검색 테스트 실패: {e}")
        return False

def test_bluepharm_improved():
    """블루팜코리아 개선된 검색 테스트"""
    logger = setup_logging()
    logger.info("=== 블루팜코리아 개선된 검색 테스트 ===")
    
    try:
        scraper = DentalScraper(headless=False)
        
        if not scraper.driver:
            logger.error("❌ WebDriver 초기화 실패")
            return False
        
        # 테스트 검색어들
        test_keywords = ["마스크", "글러브", "임플란트"]
        
        for keyword in test_keywords:
            logger.info(f"\n--- 블루팜코리아 '{keyword}' 검색 테스트 ---")
            
            # 블루팜코리아 검색 실행
            results = scraper.search_material("블루팜코리아", keyword)
            
            if results:
                logger.info(f"✅ 블루팜코리아 검색 성공! {len(results)}개 결과")
                
                # 검색 결과 출력
                for i, result in enumerate(results[:5], 1):  # 처음 5개만
                    note = f" ({result['note']})" if 'note' in result else ""
                    logger.info(f"결과 {i}: {result['name']} - {result['price']:,}원{note}")
            else:
                logger.warning(f"⚠️ 블루팜코리아 '{keyword}' 검색 결과 없음")
            
            time.sleep(2)
        
        scraper.close()
        return True
        
    except Exception as e:
        logger.error(f"❌ 블루팜코리아 개선된 검색 테스트 실패: {e}")
        return False

def test_parallel_search():
    """병렬 검색 테스트 (덴올, 블루팜코리아 포함)"""
    logger = setup_logging()
    logger.info("=== 병렬 검색 테스트 (덴올, 블루팜코리아 포함) ===")
    
    try:
        scraper = DentalScraper(headless=True)
        
        if not scraper.driver:
            logger.error("❌ WebDriver 초기화 실패")
            return False
        
        # 병렬 검색 실행
        keyword = "마스크"
        logger.info(f"'{keyword}' 병렬 검색 시작...")
        
        all_results = scraper.search_all_sites_parallel(keyword, max_workers=3)
        
        # 결과 출력
        for site, site_results in all_results.items():
            logger.info(f"\n{site}: {len(site_results)}개 결과")
            for i, result in enumerate(site_results[:3], 1):  # 최대 3개만 출력
                note = f" ({result['note']})" if 'note' in result else ""
                logger.info(f"  {i}. {result['name']} - {result['price']:,}원{note}")
        
        scraper.close()
        return True
        
    except Exception as e:
        logger.error(f"❌ 병렬 검색 테스트 실패: {e}")
        return False

def main():
    """메인 함수"""
    print("덴올과 블루팜코리아 개선된 검색 기능 테스트")
    print("=" * 60)
    
    # 테스트 실행
    tests = [
        ("덴올 개선된 검색", test_denall_improved),
        ("블루팜코리아 개선된 검색", test_bluepharm_improved),
        ("병렬 검색 (덴올, 블루팜코리아 포함)", test_parallel_search)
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
    print("\n" + "=" * 60)
    print("테스트 결과 요약:")
    print("=" * 60)
    
    success_count = sum(1 for _, result in results if result)
    total_count = len(results)
    
    for test_name, result in results:
        status = "✅ 성공" if result else "❌ 실패"
        print(f"{test_name}: {status}")
    
    print(f"\n전체 결과: {success_count}/{total_count} 성공")
    
    if success_count >= 2:
        print("🎉 덴올과 블루팜코리아 검색 기능이 개선되었습니다!")
        print("로그인 정보를 설정하면 더 완전한 기능을 사용할 수 있습니다.")
    else:
        print("❌ 일부 기능에 문제가 있습니다.")
        print("로그 파일을 확인하여 문제를 해결하세요.")

if __name__ == "__main__":
    main()