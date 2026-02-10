#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
병렬 스크래퍼 수정사항 테스트
"""

import time
import logging
from scraper_parallel import ParallelDentalScraper

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_parallel_scraper_fixes():
    """병렬 스크래퍼 수정사항 테스트"""
    
    # 사이트 정보 설정 (수정된 URL과 선택자 사용)
    sites = [
        {
            'name': '블루팜코리아',
            'url': 'https://bluepharmkorea.co.kr/',
            'username': 'songynjn',
            'password': 'Song@1009'
        },
        {
            'name': '이덴트',
            'url': 'https://www.edent.co.kr/',
            'username': '',
            'password': ''
        },
        {
            'name': 'DV몰',
            'url': 'https://www.dvmall.co.kr/',
            'username': '',
            'password': ''
        },
        {
            'name': '덴올',
            'url': 'https://www.denall.com/',
            'username': '',
            'password': ''
        },
        {
            'name': '메디컴몰',
            'url': 'https://www.medicommall.co.kr/',
            'username': '',
            'password': ''
        }
    ]
    
    # 병렬 스크래퍼 생성 (headless=False로 설정하여 브라우저 동작 확인)
    scraper = ParallelDentalScraper(max_workers=3, headless=False)
    
    try:
        logger.info("병렬 검색 테스트 시작")
        
        # 병렬 검색 실행
        start_time = time.time()
        results = scraper.search_materials_parallel(sites, "마스크")
        end_time = time.time()
        
        search_time = end_time - start_time
        
        logger.info(f"검색 완료: {len(results)}개 결과")
        logger.info(f"소요 시간: {search_time:.2f}초")
        
        # 결과 출력
        if results:
            logger.info("=== 검색 결과 ===")
            for i, result in enumerate(results, 1):
                logger.info(f"{i}. {result['site']}: {result['name']} - {result['price']:,}원")
        else:
            logger.warning("검색 결과가 없습니다.")
            
        # 성능 분석
        if search_time > 0:
            results_per_second = len(results) / search_time
            logger.info(f"성능: {results_per_second:.2f} 결과/초")
        
        return len(results) > 0
        
    except Exception as e:
        logger.error(f"테스트 실패: {e}")
        return False
        
    finally:
        scraper.close_all_drivers()
        logger.info("테스트 완료")

def test_database_fix():
    """데이터베이스 메서드 수정사항 테스트"""
    try:
        from database import DentalDatabase
        
        db = DentalDatabase()
        
        # get_materials() 메서드 테스트
        materials = db.get_materials()
        logger.info(f"데이터베이스에서 {len(materials)}개 재료 로드 성공")
        
        # get_sites() 메서드 테스트
        sites = db.get_sites()
        logger.info(f"데이터베이스에서 {len(sites)}개 사이트 로드 성공")
        
        return True
        
    except Exception as e:
        logger.error(f"데이터베이스 테스트 실패: {e}")
        return False

if __name__ == "__main__":
    logger.info("=== 병렬 스크래퍼 수정사항 테스트 시작 ===")
    
    # 데이터베이스 수정사항 테스트
    logger.info("1. 데이터베이스 수정사항 테스트")
    db_success = test_database_fix()
    
    # 병렬 스크래퍼 테스트
    logger.info("2. 병렬 스크래퍼 수정사항 테스트")
    scraper_success = test_parallel_scraper_fixes()
    
    # 결과 요약
    logger.info("=== 테스트 결과 요약 ===")
    logger.info(f"데이터베이스 수정사항: {'성공' if db_success else '실패'}")
    logger.info(f"병렬 스크래퍼 수정사항: {'성공' if scraper_success else '실패'}")
    
    if db_success and scraper_success:
        logger.info("✅ 모든 수정사항이 성공적으로 적용되었습니다!")
    else:
        logger.error("❌ 일부 수정사항에 문제가 있습니다.") 