#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
개선된 DV몰 스크래퍼 테스트
"""

from scraper import DentalScraper
import time
import logging

def setup_logging():
    """로깅 설정"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('test_dvmall_fixed.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def test_dvmall_fixed():
    """개선된 DV몰 스크래퍼 테스트"""
    logger = setup_logging()
    logger.info("=== 개선된 DV몰 스크래퍼 테스트 시작 ===")
    
    scraper = DentalScraper(headless=False)
    
    try:
        # 1. WebDriver 초기화 확인
        if not scraper.driver:
            logger.error("❌ WebDriver 초기화 실패")
            return False
        
        logger.info("✅ WebDriver 초기화 성공")
        
        # 2. DV몰 검색 테스트
        logger.info("=== DV몰 검색 테스트 ===")
        
        material_name = "마스크"
        search_results = scraper.search_material("DV몰", material_name)
        
        if search_results:
            logger.info(f"✅ DV몰 검색 성공: {len(search_results)}개 결과")
            
            # 결과 분석
            price_found_count = 0
            no_price_count = 0
            
            for i, result in enumerate(search_results[:10]):  # 처음 10개만 출력
                name = result['name']
                price = result['price']
                note = result.get('note', '')
                
                logger.info(f"{i+1}. {name} - {price:,}원 ({note})")
                
                if price > 0:
                    price_found_count += 1
                else:
                    no_price_count += 1
            
            # 통계 출력
            logger.info(f"\n=== 검색 결과 통계 ===")
            logger.info(f"총 결과 수: {len(search_results)}")
            logger.info(f"가격 발견: {price_found_count}개")
            logger.info(f"가격 없음: {no_price_count}개")
            
            if price_found_count > 0:
                logger.info("✅ DV몰에서 상품 가격을 성공적으로 추출했습니다.")
            else:
                logger.warning("⚠️ DV몰에서 가격을 추출할 수 없었습니다.")
            
        else:
            logger.warning("⚠️ DV몰 검색 결과 없음")
        
        # 3. 다른 재료로도 테스트
        logger.info("=== 다른 재료 검색 테스트 ===")
        
        test_materials = ["임플란트", "치과용 마스크", "글러브"]
        
        for material in test_materials:
            logger.info(f"검색 중: {material}")
            results = scraper.search_material("DV몰", material)
            
            if results:
                logger.info(f"  - {len(results)}개 결과")
                # 첫 번째 결과만 출력
                if results:
                    first_result = results[0]
                    logger.info(f"  - 첫 번째: {first_result['name']} - {first_result['price']:,}원")
            else:
                logger.info(f"  - 결과 없음")
            
            time.sleep(2)  # 요청 간격
        
        logger.info("=== 테스트 완료 ===")
        return True
        
    except Exception as e:
        logger.error(f"테스트 중 오류 발생: {e}")
        return False
    
    finally:
        scraper.close()
        logger.info("WebDriver 종료")

def test_dvmall_manual():
    """DV몰 수동 테스트 (브라우저에서 직접 확인)"""
    logger = setup_logging()
    logger.info("=== DV몰 수동 테스트 시작 ===")
    
    scraper = DentalScraper(headless=False)
    
    try:
        if not scraper.driver:
            logger.error("❌ WebDriver 초기화 실패")
            return False
        
        # DV몰 메인 페이지로 이동
        scraper.driver.get("https://www.dvmall.co.kr")
        time.sleep(5)
        
        logger.info("✅ DV몰 메인 페이지 접근 성공")
        logger.info(f"페이지 제목: {scraper.driver.title}")
        logger.info(f"현재 URL: {scraper.driver.current_url}")
        
        # 수동 로그인 대기
        logger.info("수동으로 로그인을 완료한 후 Enter를 눌러주세요...")
        input()
        
        # 검색 실행
        material_name = "마스크"
        logger.info(f"'{material_name}' 검색을 시작합니다...")
        
        search_results = scraper.search_material("DV몰", material_name)
        
        if search_results:
            logger.info(f"✅ 검색 성공: {len(search_results)}개 결과")
            
            # 샘플 결과 출력
            for i, result in enumerate(search_results[:5]):
                logger.info(f"{i+1}. {result['name']} - {result['price']:,}원")
        else:
            logger.warning("⚠️ 검색 결과 없음")
        
        return True
        
    except Exception as e:
        logger.error(f"테스트 중 오류: {e}")
        return False
    
    finally:
        scraper.close()

if __name__ == "__main__":
    print("DV몰 스크래퍼 테스트를 시작합니다.")
    print("1. 자동 테스트")
    print("2. 수동 테스트 (로그인 포함)")
    
    choice = input("선택하세요 (1 또는 2): ").strip()
    
    if choice == "1":
        test_dvmall_fixed()
    elif choice == "2":
        test_dvmall_manual()
    else:
        print("잘못된 선택입니다. 기본값으로 자동 테스트를 실행합니다.")
        test_dvmall_fixed() 