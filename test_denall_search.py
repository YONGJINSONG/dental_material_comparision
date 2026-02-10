from denall_price_improved import DenallPriceImprovedScraper

def test_denall_search():
    scraper = DenallPriceImprovedScraper(headless=False)
    
    try:
        # 드라이버 설정
        if not scraper.setup_driver():
            return
        
        # 로그인
        username = "songynjn8"
        password = "syj@767408"
        
        if scraper.login(username, password):
            print("✅ 로그인 성공!")
            
            # 쇼핑몰으로 이동
            if scraper.navigate_to_mall():
                print("✅ 쇼핑몰 접근 성공!")
                
                # 마스크 검색 테스트
                print("\n=== 마스크 검색 테스트 ===")
                search_keywords = ["마스크"]
                search_products = scraper.search_specific_keywords_with_price(search_keywords)
                
                if search_products:
                    print(f"\n검색 결과: {len(search_products)}개 상품")
                    for i, product in enumerate(search_products[:10], 1):
                        print(f"  {i}. {product['name']} - {product['price']:,}원 ({product['price_type']})")
                    
                    # 검색 결과 저장
                    scraper._save_results(search_products, "denall_search_results.json")
                    print(f"\n검색 결과가 'denall_search_results.json'에 저장되었습니다.")
                else:
                    print("❌ 검색 결과 없음")
                
            else:
                print("❌ 쇼핑몰 접근 실패")
        else:
            print("❌ 로그인 실패")
    
    except Exception as e:
        print(f"❌ 전체 테스트 오류: {e}")
    
    finally:
        scraper.close()

if __name__ == "__main__":
    test_denall_search() 