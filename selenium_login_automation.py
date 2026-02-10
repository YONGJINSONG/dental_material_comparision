import json
import time
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import requests

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('selenium_login.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class SeleniumLoginAutomation:
    def __init__(self):
        self.driver = None
        self.credentials = self.load_credentials()

    def load_credentials(self):
        try:
            with open('login_credentials.json', 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.error('login_credentials.json 파일을 찾을 수 없습니다.')
            return {}

    def setup_driver(self):
        chrome_options = Options()
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1280,1024')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        # chrome_options.add_argument('--headless')  # 필요시 주석 해제
        
        # Edge 드라이버 경고 방지를 위해 Chrome 드라이버 명시적 사용
        try:
            from selenium.webdriver.chrome.service import Service
            from webdriver_manager.chrome import ChromeDriverManager
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.implicitly_wait(10)
            
            # 자동화 감지 방지
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            logger.info("Chrome 드라이버 설정 완료")
            return True
        except ImportError:
            # webdriver_manager가 없는 경우 기본 방식 사용
            try:
                self.driver = webdriver.Chrome(options=chrome_options)
                self.driver.implicitly_wait(10)
                logger.info("기본 Chrome 드라이버 설정 완료")
                return True
            except Exception as e:
                logger.error(f"기본 드라이버 설정 실패: {e}")
                return False
        except Exception as e:
            logger.error(f"드라이버 설정 실패: {e}")
            return False

    def login_denall(self):
        try:
            logger.info("덴올 로그인 시작...")
            self.driver.get(self.credentials['denall']['login_url'])
            time.sleep(2)
            username_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.NAME, "username"))
            )
            password_field = self.driver.find_element(By.NAME, "password")
            username_field.clear()
            username_field.send_keys(self.credentials['denall']['username'])
            password_field.clear()
            password_field.send_keys(self.credentials['denall']['password'])
            # 최신 XPath로 로그인 버튼 클릭
            login_button = self.driver.find_element(By.XPATH, '//*[@id="dialog"]/div[2]/div[3]/div/div[2]/div[4]/button[1]')
            login_button.click()
            time.sleep(5)
            if "mall.denall.com" in self.driver.current_url or "로그아웃" in self.driver.page_source:
                logger.info("덴올 로그인 성공")
                return True
            else:
                logger.error("덴올 로그인 실패")
                return False
        except Exception as e:
            logger.error(f"덴올 로그인 중 오류: {e}")
            try:
                with open('denall_login_debug.html', 'w', encoding='utf-8') as f:
                    f.write(self.driver.page_source)
            except Exception:
                pass
            return False

    def login_bluepharm(self):
        try:
            logger.info("블루팜 로그인 시작...")
            self.driver.get(self.credentials['bluepharm']['login_url'])
            time.sleep(2)
            username_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.XPATH, '/html/body/div[1]/div[4]/div[1]/div[2]/form/div[1]/input[1]'))
            )
            password_field = self.driver.find_element(By.XPATH, '/html/body/div[1]/div[4]/div[1]/div[2]/form/div[1]/input[2]')
            username_field.clear()
            username_field.send_keys(self.credentials['bluepharm']['username'])
            password_field.clear()
            password_field.send_keys(self.credentials['bluepharm']['password'])
            login_button = self.driver.find_element(By.XPATH, '/html/body/div[1]/div[4]/div[1]/div[2]/form/div[3]/div/button/em')
            login_button.click()
            time.sleep(5)
            if "로그아웃" in self.driver.page_source or "마이페이지" in self.driver.page_source:
                logger.info("블루팜 로그인 성공")
                return True
            else:
                logger.error("블루팜 로그인 실패")
                return False
        except Exception as e:
            logger.error(f"블루팜 로그인 중 오류: {e}")
            try:
                with open('bluepharm_login_debug.html', 'w', encoding='utf-8') as f:
                    f.write(self.driver.page_source)
            except Exception:
                pass
            return False

    def login_medicommall(self):
        try:
            logger.info("메디컴몰 로그인 시작...")
            self.driver.get(self.credentials['medicommall']['login_url'])
            time.sleep(2)
            username_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.NAME, "loginId"))
            )
            password_field = self.driver.find_element(By.NAME, "loginPwd")
            username_field.clear()
            username_field.send_keys(self.credentials['medicommall']['username'])
            password_field.clear()
            password_field.send_keys(self.credentials['medicommall']['password'])
            # 정확한 XPath로 로그인 버튼 찾기
            login_button = self.driver.find_element(By.XPATH, "//*[@id='formLogin']/div[1]/button")
            login_button.click()
            time.sleep(5)
            if "로그아웃" in self.driver.page_source or "마이페이지" in self.driver.page_source:
                logger.info("메디컴몰 로그인 성공")
                return True
            else:
                logger.error("메디컴몰 로그인 실패")
                return False
        except Exception as e:
            logger.error(f"메디컴몰 로그인 중 오류: {e}")
            # 디버깅을 위해 HTML 저장
            try:
                with open('medicommall_login_debug.html', 'w', encoding='utf-8') as f:
                    f.write(self.driver.page_source)
                logger.info("메디컴몰 로그인 페이지 HTML이 medicommall_login_debug.html에 저장되었습니다.")
            except Exception:
                pass
            return False

    def extract_cookies(self, site_name):
        try:
            cookies = self.driver.get_cookies()
            cookie_dict = {cookie['name']: cookie['value'] for cookie in cookies}
            with open(f'{site_name}_cookies.json', 'w', encoding='utf-8') as f:
                json.dump(cookie_dict, f, ensure_ascii=False, indent=2)
            logger.info(f"{site_name} 쿠키 추출 완료: {len(cookies)}개")
            return cookie_dict
        except Exception as e:
            logger.error(f"{site_name} 쿠키 추출 중 오류: {e}")
            return {}

    def test_cookies(self, site_name, cookies):
        try:
            session = requests.Session()
            for name, value in cookies.items():
                session.cookies.set(name, value)
            test_urls = {
                'denall': 'https://mall.denall.com/',
                'bluepharm': 'https://bluepharmkorea.co.kr/',
                'medicommall': 'https://www.medicommall.co.kr/'
            }
            if site_name in test_urls:
                response = session.get(test_urls[site_name])
                if response.status_code == 200:
                    logger.info(f"{site_name} 쿠키 테스트 성공")
                    return True
                else:
                    logger.error(f"{site_name} 쿠키 테스트 실패: {response.status_code}")
                    return False
        except Exception as e:
            logger.error(f"{site_name} 쿠키 테스트 중 오류: {e}")
            return False

    def run_login_automation(self):
        if not self.setup_driver():
            return
        try:
            sites_to_login = ['denall', 'bluepharm', 'medicommall']
            login_functions = {
                'denall': self.login_denall,
                'bluepharm': self.login_bluepharm,
                'medicommall': self.login_medicommall
            }
            for site in sites_to_login:
                if site in self.credentials and self.credentials[site].get('enabled', False):
                    logger.info(f"=== {site.upper()} 로그인 시작 ===")
                    if login_functions[site]():
                        cookies = self.extract_cookies(site)
                        if cookies:
                            self.test_cookies(site, cookies)
                    else:
                        logger.error(f"{site} 로그인 실패")
                    time.sleep(3)
        finally:
            if self.driver:
                self.driver.quit()
                logger.info("브라우저 종료")

def main():
    automation = SeleniumLoginAutomation()
    automation.run_login_automation()

if __name__ == "__main__":
    main() 