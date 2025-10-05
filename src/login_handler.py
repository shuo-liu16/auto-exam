"""
登录处理模块
负责处理网站登录逻辑
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


class LoginHandler:
    """登录处理器，负责网站登录功能"""
    
    def __init__(self, browser_manager):
        """
        初始化登录处理器
        
        Args:
            browser_manager: BrowserManager实例
        """
        self.browser_manager = browser_manager
        self.driver = browser_manager.driver
        self.wait = browser_manager.wait
    
    def login(self, username, password, username_field_id="phone", password_field_id="pwd", 
              login_button_class="btn-big-blue"):
        """
        使用给定的账号密码登录网站
        
        Args:
            username: 用户名或手机号
            password: 密码
            username_field_id: 用户名字段的ID
            password_field_id: 密码字段的ID
            login_button_class: 登录按钮的class名称
            
        Returns:
            bool: 登录是否成功
        """
        if self.driver is None:
            print("❌ 浏览器未打开，无法登录")
            return False
        
        try:
            # 等待并输入用户名/手机号
            username_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, username_field_id))
            )
            username_field.clear()
            username_field.send_keys(username)
            print(f"✅ 已输入用户名: {username}")
            
            # 输入密码
            password_field = self.driver.find_element(By.ID, password_field_id)
            password_field.clear()
            password_field.send_keys(password)
            print("✅ 已输入密码")
            
            # 点击登录按钮
            login_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CLASS_NAME, login_button_class))
            )
            login_button.click()
            print("✅ 已点击登录按钮")
            
            # 等待页面标题变化（从"登录"变成其他内容）
            WebDriverWait(self.driver, 20).until(
                lambda driver: driver.title != "登录" and driver.title != ""
            )
            
            print(f"✅ 登录成功！页面标题变为: {self.driver.title}")
            return True
            
        except TimeoutException:
            print("❌ 登录超时，请检查页面元素是否正确")
            self.browser_manager.take_screenshot("login_timeout.png")
            return False
        except Exception as e:
            print(f"❌ 登录失败: {e}")
            self.browser_manager.take_screenshot("login_error.png")
            return False
    
    def is_logged_in(self, expected_title_contains=None):
        """
        检查是否已登录
        
        Args:
            expected_title_contains: 期望的页面标题包含的文本
            
        Returns:
            bool: 是否已登录
        """
        if self.driver is None:
            return False
        
        current_title = self.driver.title
        if expected_title_contains:
            return expected_title_contains in current_title
        else:
            # 简单判断：不是登录页面就认为已登录
            return current_title != "登录" and current_title != ""
