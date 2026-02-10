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
            logging.FileHandler('improvements_test.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def test_improvements():
    """개선사항 테스트"""
    logger = setup_logging()
    logger.info("=== 개선사항 테스트 ===")
    
    try:
        scraper = DentalScraper(headless=False)
        
        if not scraper.driver:
            logger.error("❌ WebDriver 초기화 실패")
            return False
        
        # 테스트 검색어
        test_keywords = ["마스크"]
        
        for keyword in test_keywords:
            logger.info(f"\n--- '{keyword}' 검색 테스트 ---")
            
            # 블루팜코리아 테스트
            logger.info("1. 블루팜코리아 테스트")
            bluepharm_results = scraper.search_material("블루팜코리아", keyword)
            if bluepharm_results:
                logger.info(f"✅ 블루팜코리아: {len(bluepharm_results)}개 결과")
                for i, result in enumerate(bluepharm_results[:3], 1):
                    note = f" ({result['note']})" if 'note' in result else ""
                    logger.info(f"  결과 {i}: {result['name']} - {result['price']:,}원{note}")
            else:
                logger.warning("⚠️ 블루팜코리아: 결과 없음")
            
            time.sleep(3)
            
            # 덴올 테스트
            logger.info("2. 덴올 테스트")
            denall_results = scraper.search_material("덴올", keyword)
            if denall_results:
                logger.info(f"✅ 덴올: {len(denall_results)}개 결과")
                for i, result in enumerate(denall_results[:3], 1):
                    note = f" ({result['note']})" if 'note' in result else ""
                    logger.info(f"  결과 {i}: {result['name']} - {result['price']:,}원{note}")
            else:
                logger.warning("⚠️ 덴올: 결과 없음")
            
            time.sleep(3)
        
        scraper.close()
        return True
        
    except Exception as e:
        logger.error(f"❌ 개선사항 테스트 실패: {e}")
        return False

if __name__ == "__main__":
    test_improvements() 