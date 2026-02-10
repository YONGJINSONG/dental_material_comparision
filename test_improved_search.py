#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
개선된 검색 기능 테스트
"""

import logging
import time
from scraper import DentalScraper

def test_improved_search():
    """개선된 검색 기능 테스트"""
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    logger = logging.getLogger(__name__)
    
    logger.info("=== 개선된 검색 기능 테스트 시작 ===")
    
    # 스크래퍼 초기화
    scraper = DentalScraper(headless=True)
    
    if not scraper.driver:
        logger.error("WebDriver 초기화 실패")
        return
    
    try:
        # 테스트할 재료들
        test_materials = ["마스크", "글러브", "치과용"]
        
        for material in test_materials:
            logger.info(f"\n🔍 {material} 검색 테스트 시작")
            
            # 덴올 검색 테스트 (성능 개선)
            logger.info("📋 덴올 검색 테스트")
            start_time = time.time()
            denall_results = scraper.search_material("덴올", material)
            denall_time = time.time() - start_time
            
            logger.info(f"덴올 결과: {len(denall_results)}개 (소요시간: {denall_time:.2f}초)")
            for i, result in enumerate(denall_results[:5], 1):
                logger.info(f"   {i}. {result['name']} - {result['price']:,}원")
            
            # 블루팜코리아 검색 테스트 (성능 개선)
            logger.info("📋 블루팜코리아 검색 테스트")
            start_time = time.time()
            bluepharm_results = scraper.search_material("블루팜코리아", material)
            bluepharm_time = time.time() - start_time
            
            logger.info(f"블루팜코리아 결과: {len(bluepharm_results)}개 (소요시간: {bluepharm_time:.2f}초)")
            for i, result in enumerate(bluepharm_results[:5], 1):
                logger.info(f"   {i}. {result['name']} - {result['price']:,}원")
            
            # 메디컴몰 검색 테스트 (성능 개선)
            logger.info("📋 메디컴몰 검색 테스트")
            start_time = time.time()
            medicommall_results = scraper.search_material("메디컴몰", material)
            medicommall_time = time.time() - start_time
            
            logger.info(f"메디컴몰 결과: {len(medicommall_results)}개 (소요시간: {medicommall_time:.2f}초)")
            for i, result in enumerate(medicommall_results[:5], 1):
                logger.info(f"   {i}. {result['name']} - {result['price']:,}원")
            
            # 성능 요약
            logger.info(f"\n📊 {material} 검색 성능 요약:")
            logger.info(f"   덴올: {denall_time:.2f}초")
            logger.info(f"   블루팜코리아: {bluepharm_time:.2f}초")
            logger.info(f"   메디컴몰: {medicommall_time:.2f}초")
            
            # 성능 기준 확인
            if denall_time < 10:
                logger.info("✅ 덴올 검색 성능 개선됨 (10초 미만)")
            else:
                logger.warning(f"⚠️ 덴올 검색 시간이 여전히 김: {denall_time:.2f}초")
            
            if bluepharm_time < 15:
                logger.info("✅ 블루팜코리아 검색 성능 개선됨 (15초 미만)")
            else:
                logger.warning(f"⚠️ 블루팜코리아 검색 시간이 여전히 김: {bluepharm_time:.2f}초")
            
            if medicommall_time < 15:
                logger.info("✅ 메디컴몰 검색 성능 개선됨 (15초 미만)")
            else:
                logger.warning(f"⚠️ 메디컴몰 검색 시간이 여전히 김: {medicommall_time:.2f}초")
            
            time.sleep(2)  # 다음 검색 전 대기
    
    except Exception as e:
        logger.error(f"테스트 중 오류 발생: {e}")
    
    finally:
        # WebDriver 종료
        scraper.close()
        logger.info("=== 테스트 완료 ===")

if __name__ == "__main__":
    test_improved_search() 