#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
빠른 파싱 테스트 스크립트
"""

import time
import logging
from bluepharm_ultra_fast import BluepharmUltraFastScraper
from medicommall_ultra_fast import MedicommallUltraFastScraper

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_bluepharm_parsing():
    """블루팜코리아 파싱 테스트"""
    logger.info("=== 블루팜코리아 파싱 테스트 ===")
    
    scraper = BluepharmUltraFastScraper()
    if not scraper.driver:
        logger.error("블루팜코리아 WebDriver 초기화 실패")
        return
    
    try:
        start_time = time.time()
        results = scraper.search_material('마스크')
        end_time = time.time()
        
        logger.info(f"블루팜코리아 검색 시간: {end_time - start_time:.2f}초")
        logger.info(f"블루팜코리아 결과 수: {len(results)}")
        
        for i, result in enumerate(results, 1):
            logger.info(f"  {i}. {result['name']} ({result['price']:,}원) - {result['note']}")
            
    except Exception as e:
        logger.error(f"블루팜코리아 테스트 실패: {e}")
    finally:
        scraper.close()

def test_medicommall_parsing():
    """메디컴몰 파싱 테스트"""
    logger.info("=== 메디컴몰 파싱 테스트 ===")
    
    scraper = MedicommallUltraFastScraper()
    
    try:
        start_time = time.time()
        results = scraper.search_material('마스크')
        end_time = time.time()
        
        logger.info(f"메디컴몰 검색 시간: {end_time - start_time:.2f}초")
        logger.info(f"메디컴몰 결과 수: {len(results)}")
        
        for i, result in enumerate(results, 1):
            logger.info(f"  {i}. {result['name']} ({result['price']:,}원) - {result['note']}")
            
    except Exception as e:
        logger.error(f"메디컴몰 테스트 실패: {e}")

if __name__ == "__main__":
    test_bluepharm_parsing()
    print("\n" + "="*50 + "\n")
    test_medicommall_parsing() 