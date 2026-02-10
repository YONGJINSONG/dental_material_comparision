#!/usr/bin/env python3
# -*- coding: utf-8 -*-

def fix_scraper():
    """scraper.py의 들여쓰기 문제를 수정"""
    
    with open('scraper.py', 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # 1460번째 줄 수정 (0-based index로 1459)
    if len(lines) > 1459:
        # 잘못된 들여쓰기 수정
        if lines[1459].strip() == '# 개별 상품 로그 제거로 성능 향상':
            lines[1459] = '                                    # 개별 상품 로그 제거로 성능 향상\n'
    
    # 수정된 내용 저장
    with open('scraper.py', 'w', encoding='utf-8') as f:
        f.writelines(lines)
    
    print("scraper.py 수정 완료")

if __name__ == "__main__":
    fix_scraper() 