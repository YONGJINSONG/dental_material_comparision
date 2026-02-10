#!/usr/bin/env python3
# -*- coding: utf-8 -*-

def fix_scraper():
    """scraper.py의 except 문 문제를 수정"""
    
    with open('scraper.py', 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # 1469번째 줄 수정 (0-based index로 1468)
    if len(lines) > 1468:
        # 잘못된 except 문을 올바른 위치로 수정
        if 'except Exception as e:' in lines[1468]:
            # 이전 try 블록을 찾아서 올바른 위치에 배치
            # 1468번째 줄을 제거하고 올바른 위치에 배치
            lines[1468] = '                    except Exception as e:\n'
            lines[1469] = '                        continue  # 개별 상품 오류는 무시하고 계속 진행\n'
    
    # 수정된 내용 저장
    with open('scraper.py', 'w', encoding='utf-8') as f:
        f.writelines(lines)
    
    print("scraper.py except 문 수정 완료")

if __name__ == "__main__":
    fix_scraper() 