"""
登录处理模块
负责处理网站登录逻辑
"""

import time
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
        
    def smart_enter_exam(self):
        """智能处理考试入口：有同意就点击同意，有进入按钮就点击进入"""
        try:
            # 1. 先检查是否有同意选项需要点击
            agreement_elements = self.browser_manager.driver.find_elements(By.CLASS_NAME, "face_agreement")
            if agreement_elements:
                for element in agreement_elements:
                    check_icon = element.find_element(By.CLASS_NAME, "agree_check")
                    if "agree_checked" not in check_icon.get_attribute("class"):
                        element.click()
                        print("✅ 已点击同意协议")
                        time.sleep(1)  # 等待界面更新
                        break
            
            # 2. 检查是否有进入考试按钮
            start_buttons1 = self.browser_manager.driver.find_elements(By.CLASS_NAME, "entrybtn")

            if start_buttons1:
                start_buttons1[0].click()

            # 3. 重复确认
            start_buttons2 = self.browser_manager.driver.find_elements(By.ID, "tabIntoexam2")
            
            if start_buttons2:
                start_buttons2[0].click()
                # 进行手动验证，绕过滑块验证
                time.sleep(5)  
                print("🎯 请进行手动滑块验证！")
                if self.wait_for_exam_page():
                    print("🎯 已进入考试")
                    return True
                else:
                    print("🎯 手动验证失败！")
                    return False
            else:
                print("📝 没有找到进入按钮，可能已直接进入答题界面")
                return True  # 没有进入按钮也返回成功，因为可能已经在答题页面
                
        except Exception as e:
            print(f"❌ 处理考试入口时出错: {e}")
            return False
        
    def wait_for_exam_page(self, timeout=15):
        """等待并确认进入考试页面"""
        try:
            # 等待URL变化
            original_url = self.driver.current_url
            WebDriverWait(self.driver, timeout).until(EC.url_changes(original_url))
            
            current_url = self.driver.current_url
            print(f"✅ 页面已跳转: {current_url}")
            
            return True

        except TimeoutException:
            print("❌ 页面跳转超时")
            return False