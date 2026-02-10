import sqlite3
import pandas as pd
from datetime import datetime
import os

class DentalDatabase:
    def __init__(self, db_path="dental_materials.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """데이터베이스 초기화 및 테이블 생성"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 재료 정보 테이블
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS materials (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT,
                frequency TEXT DEFAULT '중빈도',
                avg_interval INTEGER DEFAULT 30,
                safety_stock INTEGER DEFAULT 10,
                reorder_point INTEGER DEFAULT 5,
                current_stock INTEGER DEFAULT 0,
                unit TEXT DEFAULT '개',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 사이트 정보 테이블
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                url TEXT NOT NULL,
                username TEXT,
                password TEXT,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 가격 정보 테이블
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS prices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                material_id INTEGER,
                site_id INTEGER,
                price REAL,
                currency TEXT DEFAULT 'KRW',
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (material_id) REFERENCES materials (id),
                FOREIGN KEY (site_id) REFERENCES sites (id)
            )
        ''')
        
        # 주문 기록 테이블
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                material_id INTEGER,
                site_id INTEGER,
                quantity INTEGER,
                order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_ordered BOOLEAN DEFAULT 0,
                FOREIGN KEY (material_id) REFERENCES materials (id),
                FOREIGN KEY (site_id) REFERENCES sites (id)
            )
        ''')
        
        # 기본 사이트 데이터 삽입
        default_sites = [
            ('이덴트', 'https://edent.co.kr', '', '', 1),
            ('DV몰', 'https://www.dvmall.co.kr', '', '', 1),
            ('덴올', 'https://www.denall.com', '', '', 1),
            ('메디컴몰', 'https://www.medicommall.co.kr', '', '', 1),
            ('블루팜코리아', 'https://bluepharmkorea.co.kr', '', '', 1)
        ]
        
        cursor.execute('SELECT COUNT(*) FROM sites')
        if cursor.fetchone()[0] == 0:
            cursor.executemany('''
                INSERT INTO sites (name, url, username, password, is_active)
                VALUES (?, ?, ?, ?, ?)
            ''', default_sites)
        
        conn.commit()
        conn.close()
    
    def add_material(self, name, category, frequency='중빈도', avg_interval=30, 
                    safety_stock=10, reorder_point=5, current_stock=0, unit='개'):
        """재료 추가"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO materials (name, category, frequency, avg_interval, 
                                 safety_stock, reorder_point, current_stock, unit)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (name, category, frequency, avg_interval, safety_stock, reorder_point, current_stock, unit))
        
        material_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return material_id
    
    def get_materials(self):
        """모든 재료 조회"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query('SELECT * FROM materials ORDER BY name', conn)
        conn.close()
        return df
    
    def update_material(self, material_id, **kwargs):
        """재료 정보 업데이트"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        update_fields = []
        values = []
        for key, value in kwargs.items():
            if key in ['name', 'category', 'frequency', 'avg_interval', 'safety_stock', 
                      'reorder_point', 'current_stock', 'unit']:
                update_fields.append(f"{key} = ?")
                values.append(value)
        
        if update_fields:
            update_fields.append("updated_at = CURRENT_TIMESTAMP")
            values.append(material_id)
            
            query = f"UPDATE materials SET {', '.join(update_fields)} WHERE id = ?"
            cursor.execute(query, values)
            conn.commit()
        
        conn.close()
    
    def delete_material(self, material_id):
        """재료 삭제"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM materials WHERE id = ?', (material_id,))
        conn.commit()
        conn.close()
    
    def add_site(self, name, url, username='', password=''):
        """사이트 추가"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO sites (name, url, username, password)
            VALUES (?, ?, ?, ?)
        ''', (name, url, username, password))
        
        site_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return site_id
    
    def get_sites(self):
        """모든 사이트 조회"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query('SELECT * FROM sites ORDER BY name', conn)
        conn.close()
        return df
    
    def update_site(self, site_id, **kwargs):
        """사이트 정보 업데이트"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        update_fields = []
        values = []
        for key, value in kwargs.items():
            if key in ['name', 'url', 'username', 'password', 'is_active']:
                update_fields.append(f"{key} = ?")
                values.append(value)
        
        if update_fields:
            values.append(site_id)
            query = f"UPDATE sites SET {', '.join(update_fields)} WHERE id = ?"
            cursor.execute(query, values)
            conn.commit()
        
        conn.close()
    
    def delete_site(self, site_id):
        """사이트 삭제"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM sites WHERE id = ?', (site_id,))
        conn.commit()
        conn.close()
    
    def add_price(self, material_id, site_id, price):
        """가격 정보 추가/업데이트"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 기존 가격 정보가 있는지 확인
        cursor.execute('SELECT id FROM prices WHERE material_id = ? AND site_id = ?', 
                      (material_id, site_id))
        existing = cursor.fetchone()
        
        if existing:
            cursor.execute('''
                UPDATE prices SET price = ?, last_updated = CURRENT_TIMESTAMP
                WHERE material_id = ? AND site_id = ?
            ''', (price, material_id, site_id))
        else:
            cursor.execute('''
                INSERT INTO prices (material_id, site_id, price)
                VALUES (?, ?, ?)
            ''', (material_id, site_id, price))
        
        conn.commit()
        conn.close()
    
    def get_prices(self, material_id=None):
        """가격 정보 조회"""
        conn = sqlite3.connect(self.db_path)
        
        if material_id:
            query = '''
                SELECT p.*, m.name as material_name, s.name as site_name
                FROM prices p
                JOIN materials m ON p.material_id = m.id
                JOIN sites s ON p.site_id = s.id
                WHERE p.material_id = ?
                ORDER BY p.price
            '''
            df = pd.read_sql_query(query, conn, params=(material_id,))
        else:
            query = '''
                SELECT p.*, m.name as material_name, s.name as site_name
                FROM prices p
                JOIN materials m ON p.material_id = m.id
                JOIN sites s ON p.site_id = s.id
                ORDER BY m.name, p.price
            '''
            df = pd.read_sql_query(query, conn)
        
        conn.close()
        return df
    
    def add_order(self, material_id, site_id, quantity, is_ordered=False):
        """주문 기록 추가"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO orders (material_id, site_id, quantity, is_ordered)
            VALUES (?, ?, ?, ?)
        ''', (material_id, site_id, quantity, is_ordered))
        
        order_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return order_id
    
    def get_orders(self):
        """주문 기록 조회"""
        conn = sqlite3.connect(self.db_path)
        query = '''
            SELECT o.*, m.name as material_name, s.name as site_name
            FROM orders o
            JOIN materials m ON o.material_id = m.id
            JOIN sites s ON o.site_id = s.id
            ORDER BY o.order_date DESC
        '''
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    
    def update_order_status(self, order_id, is_ordered):
        """주문 상태 업데이트"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('UPDATE orders SET is_ordered = ? WHERE id = ?', (is_ordered, order_id))
        conn.commit()
        conn.close()
    
    def get_low_stock_materials(self):
        """재주문이 필요한 재료 조회"""
        conn = sqlite3.connect(self.db_path)
        query = '''
            SELECT * FROM materials 
            WHERE current_stock <= reorder_point
            ORDER BY current_stock ASC
        '''
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df 