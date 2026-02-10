#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
개선된 스크래퍼 테스트 스크립트
"""

import time
import logging
from scraper import DentalScraper

def setup_logging():
    """로깅 설정"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('test_improved_scraper.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger('TestImproved')

def test_improved_scraper():
    """개선된 스크래퍼 테스트"""
    logger = setup_logging()
    logger.info("=== 개선된 스크래퍼 테스트 시작 ===")
    
    scraper = DentalScraper(headless=False)
    
    if not scraper.driver:
        logger.error("WebDriver 초기화 실패")
        return
    
    try:
        # 테스트 검색어
        test_keywords = ["마스크", "글러브", "치과용"]
        
        for keyword in test_keywords:
            logger.info(f"\n=== '{keyword}' 검색 테스트 ===")
            
            # 덴올 테스트
            logger.info("덴올 검색 테스트...")
            denall_results = scraper.search_material("덴올", keyword)
            
            if denall_results:
                logger.info(f"덴올 검색 성공: {len(denall_results)}개 결과")
                for i, result in enumerate(denall_results[:3], 1):
                    logger.info(f"  덴올 결과 {i}: {result['name']} - {result['price']:,}원")
            else:
                logger.warning("덴올 검색 결과 없음")
            
            time.sleep(2)
            
            # 블루팜코리아 테스트
            logger.info("블루팜코리아 검색 테스트...")
            bluepharm_results = scraper.search_material("블루팜코리아", keyword)
            
            if bluepharm_results:
                logger.info(f"블루팜코리아 검색 성공: {len(bluepharm_results)}개 결과")
                for i, result in enumerate(bluepharm_results[:3], 1):
                    logger.info(f"  블루팜코리아 결과 {i}: {result['name']} - {result['price']:,}원")
            else:
                logger.warning("블루팜코리아 검색 결과 없음")
            
            time.sleep(2)
    
    except Exception as e:
        logger.error(f"테스트 중 오류 발생: {e}")
    
    finally:
        scraper.close()
        logger.info("테스트 완료")

if __name__ == "__main__":
    test_improved_scraper() 