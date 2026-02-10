#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
개선된 메디컴몰 스크래퍼 테스트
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
            logging.FileHandler('test_medicommall_improved.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def test_medicommall_improved():
    """개선된 메디컴몰 스크래퍼 테스트"""
    logger = setup_logging()
    logger.info("=== 개선된 메디컴몰 스크래퍼 테스트 시작 ===")
    
    scraper = DentalScraper(headless=False)
    
    try:
        # 1. WebDriver 초기화 확인
        if not scraper.driver:
            logger.error("❌ WebDriver 초기화 실패")
            return False
        
        logger.info("✅ WebDriver 초기화 성공")
        
        # 2. 메디컴몰 로그인 테스트 (실제 계정 정보로 변경 필요)
        logger.info("=== 메디컴몰 로그인 테스트 ===")
        
        username = "test_user"  # 실제 아이디로 변경
        password = "test_password"  # 실제 비밀번호로 변경
        
        login_success = scraper.login_to_site(
            site_name="메디컴몰",
            url="https://www.medicommall.co.kr",
            username=username,
            password=password
        )
        
        if login_success:
            logger.info("✅ 메디컴몰 로그인 성공")
        else:
            logger.warning("⚠️ 메디컴몰 로그인 실패 (비로그인 상태로 진행)")
        
        # 3. 메디컴몰 검색 테스트
        logger.info("=== 메디컴몰 검색 테스트 ===")
        
        material_name = "마스크"
        search_results = scraper.search_material("메디컴몰", material_name)
        
        if search_results:
            logger.info(f"✅ 메디컴몰 검색 성공: {len(search_results)}개 결과")
            
            # 결과 분석
            login_required_count = 0
            price_found_count = 0
            no_price_count = 0
            
            for i, result in enumerate(search_results[:10]):  # 처음 10개만 출력
                name = result['name']
                price = result['price']
                note = result.get('note', '')
                
                logger.info(f"{i+1}. {name} - {price:,}원 ({note})")
                
                if note == '로그인 필요':
                    login_required_count += 1
                elif price > 0:
                    price_found_count += 1
                else:
                    no_price_count += 1
            
            # 통계 출력
            logger.info(f"\n=== 검색 결과 통계 ===")
            logger.info(f"총 결과 수: {len(search_results)}")
            logger.info(f"로그인 필요: {login_required_count}개")
            logger.info(f"가격 발견: {price_found_count}개")
            logger.info(f"가격 없음: {no_price_count}개")
            
            if login_required_count > 0:
                logger.info("💡 로그인이 필요한 상품이 있습니다. 실제 계정으로 로그인하면 가격을 확인할 수 있습니다.")
            
            if price_found_count > 0:
                logger.info("✅ 일부 상품의 가격을 성공적으로 추출했습니다.")
            
        else:
            logger.warning("⚠️ 메디컴몰 검색 결과 없음")
        
        # 4. 다른 재료로도 테스트
        logger.info("=== 다른 재료 검색 테스트 ===")
        
        test_materials = ["임플란트", "치과용 마스크", "글러브"]
        
        for material in test_materials:
            logger.info(f"검색 중: {material}")
            results = scraper.search_material("메디컴몰", material)
            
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

def test_medicommall_without_login():
    """로그인 없이 메디컴몰 검색 테스트"""
    logger = setup_logging()
    logger.info("=== 로그인 없이 메디컴몰 검색 테스트 ===")
    
    scraper = DentalScraper(headless=False)
    
    try:
        if not scraper.driver:
            logger.error("❌ WebDriver 초기화 실패")
            return False
        
        # 로그인 없이 바로 검색
        material_name = "마스크"
        search_results = scraper.search_material("메디컴몰", material_name)
        
        if search_results:
            logger.info(f"✅ 검색 성공: {len(search_results)}개 결과")
            
            # 로그인 필요 상품 비율 확인
            login_required = [r for r in search_results if r.get('note') == '로그인 필요']
            price_found = [r for r in search_results if r['price'] > 0]
            
            logger.info(f"로그인 필요: {len(login_required)}개 ({len(login_required)/len(search_results)*100:.1f}%)")
            logger.info(f"가격 발견: {len(price_found)}개 ({len(price_found)/len(search_results)*100:.1f}%)")
            
            # 샘플 결과 출력
            for i, result in enumerate(search_results[:5]):
                logger.info(f"{i+1}. {result['name']} - {result['price']:,}원 ({result.get('note', '')})")
        else:
            logger.warning("⚠️ 검색 결과 없음")
        
        return True
        
    except Exception as e:
        logger.error(f"테스트 중 오류: {e}")
        return False
    
    finally:
        scraper.close()

if __name__ == "__main__":
    print("메디컴몰 스크래퍼 테스트를 시작합니다.")
    print("1. 로그인 없이 테스트")
    print("2. 로그인 포함 테스트 (실제 계정 필요)")
    
    choice = input("선택하세요 (1 또는 2): ").strip()
    
    if choice == "1":
        test_medicommall_without_login()
    elif choice == "2":
        test_medicommall_improved()
    else:
        print("잘못된 선택입니다. 기본값으로 로그인 없이 테스트를 실행합니다.")
        test_medicommall_without_login() 