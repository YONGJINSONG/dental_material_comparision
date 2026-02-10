#!/usr/bin/env python3
import requests
import json

# 세션 설정
session = requests.Session()
session.headers.update({
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
})

# 쿠키 로드
cookies = {}
try:
    with open('cookie_settings.json', 'r', encoding='utf-8') as f:
        cookies = json.load(f)
except:
    pass

if cookies.get('medicommall_gd5sessid'):
    session.cookies.set('GD5SESSID', cookies['medicommall_gd5sessid'], domain='.medicommall.co.kr')
    print("메디컴몰 쿠키 로드 완료")

# 상품 상세페이지 가져오기 (첫 번째 상품)
url = "https://www.medicommall.co.kr/goods/goods_view.php?goodsNo=1000000616"
resp = session.get(url, timeout=10)

# HTML 저장
with open('medicommall_goods_view_1000000616.html', 'w', encoding='utf-8') as f:
    f.write(resp.text)

print("메디컴몰 상품 상세페이지 HTML 저장 완료")
print(f"응답 상태 코드: {resp.status_code}")
print(f"상품 URL: {url}") 