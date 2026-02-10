#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
메디컴몰 로그인 정보 업데이트 스크립트
"""

import sqlite3

def update_medicommall_login():
    """메디컴몰 로그인 정보 업데이트"""
    
    # 데이터베이스 연결
    conn = sqlite3.connect('dental_materials.db')
    cursor = conn.cursor()
    
    try:
        print("=== 메디컴몰 로그인 정보 업데이트 ===")
        
        # 메디컴몰 사이트 ID 확인
        cursor.execute("SELECT id, name, url, username, password FROM sites WHERE name = '메디컴몰'")
        site_info = cursor.fetchone()
        
        if site_info:
            site_id, name, url, current_username, current_password = site_info
            print(f"현재 메디컴몰 정보:")
            print(f"  ID: {site_id}")
            print(f"  이름: {name}")
            print(f"  URL: {url}")
            print(f"  현재 아이디: {current_username}")
            print(f"  현재 비밀번호: {current_password}")
            
            # 새로운 로그인 정보 설정
            new_username = 'songynjn'
            new_password = 'syj@767408'
            
            print(f"\n새로운 로그인 정보:")
            print(f"  아이디: {new_username}")
            print(f"  비밀번호: {new_password}")
            
            # 업데이트 실행
            cursor.execute("""
                UPDATE sites 
                SET username = ?, password = ? 
                WHERE id = ?
            """, (new_username, new_password, site_id))
            
            conn.commit()
            print(f"\n✅ 메디컴몰 로그인 정보 업데이트 완료!")
            
            # 업데이트된 정보 확인
            cursor.execute("SELECT id, name, url, username, password FROM sites WHERE name = '메디컴몰'")
            updated_info = cursor.fetchone()
            print(f"\n업데이트된 메디컴몰 정보:")
            print(f"  ID: {updated_info[0]}")
            print(f"  이름: {updated_info[1]}")
            print(f"  URL: {updated_info[2]}")
            print(f"  새로운 아이디: {updated_info[3]}")
            print(f"  새로운 비밀번호: {updated_info[4]}")
            
        else:
            print("❌ 메디컴몰 사이트를 찾을 수 없습니다.")
            
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        conn.rollback()
        
    finally:
        conn.close()

if __name__ == "__main__":
    update_medicommall_login() 