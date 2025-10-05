"""
浏览器管理模块
负责浏览器的初始化、配置和基础操作
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
import os


class BrowserManager:
    """浏览器管理器，负责浏览器的初始化和管理"""
    
    def __init__(self, driver_path=None):
        self.driver = None
        self.wait = None
        self._setup_browser(driver_path)
    
    def _setup_browser(self, driver_path=None):
        """设置浏览器驱动"""
        chrome_options = Options()
        
        # 基础反检测配置
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option("useAutomationExtension", False)
        chrome_options.add_argument("--start-maximized")
        
        # 设置驱动路径
        if not driver_path:
            driver_path = os.path.join("src", "driver", "chromedriver.exe")
        
        try:
            service = Service(executable_path=driver_path)
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.execute_script(
                "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
            )
            self.wait = WebDriverWait(self.driver, 10)
            print("✅ 浏览器启动成功")
        except Exception as e:
            print(f"❌ 浏览器启动失败: {e}")
            raise
    
    def open_url(self, url):
        """打开指定URL"""
        if self.driver is None:
            print("❌ 浏览器未初始化，无法打开网站")
            return False
        
        try:
            self.driver.get(url)
            print(f"🌐 已打开: {self.driver.title}")
            return True
        except Exception as e:
            print(f"❌ 打开URL失败: {e}")
            return False
    
    def get_title(self):
        """获取当前页面标题"""
        if self.driver:
            return self.driver.title
        return None
    
    def take_screenshot(self, filename="screenshot.png"):
        """截取屏幕截图"""
        if self.driver:
            try:
                self.driver.save_screenshot(filename)
                print(f"📸 已保存截图: {filename}")
                return True
            except Exception as e:
                print(f"❌ 截图失败: {e}")
                return False
        return False
    
    def close(self):
        """关闭浏览器"""
        if self.driver:
            self.driver.quit()
            print("🔚 浏览器已关闭")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
