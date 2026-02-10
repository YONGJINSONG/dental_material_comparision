#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import time
import logging
from scraper import DentalScraper

def setup_logging():
    """로깅 설정"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('bluepharm_parsing_test.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def test_bluepharm_parsing():
    """블루팜코리아 파싱 테스트"""
    logger = setup_logging()
    logger.info("=== 블루팜코리아 파싱 테스트 ===")
    
    try:
        scraper = DentalScraper(headless=False)
        
        if not scraper.driver:
            logger.error("❌ WebDriver 초기화 실패")
            return False
        
        # 테스트 검색어
        test_keywords = ["마스크", "글러브"]
        
        for keyword in test_keywords:
            logger.info(f"\n--- 블루팜코리아 '{keyword}' 검색 테스트 ---")
            
            # 블루팜코리아 검색 실행
            results = scraper.search_material("블루팜코리아", keyword)
            
            if results:
                logger.info(f"✅ 블루팜코리아 검색 성공! {len(results)}개 결과")
                
                # 검색 결과 출력
                for i, result in enumerate(results[:10], 1):  # 처음 10개만
                    note = f" ({result['note']})" if 'note' in result else ""
                    logger.info(f"결과 {i}: {result['name']} - {result['price']:,}원{note}")
            else:
                logger.warning(f"⚠️ 블루팜코리아 '{keyword}' 검색 결과 없음")
            
            time.sleep(3)
        
        scraper.close()
        return True
        
    except Exception as e:
        logger.error(f"❌ 블루팜코리아 파싱 테스트 실패: {e}")
        return False

if __name__ == "__main__":
    test_bluepharm_parsing() 