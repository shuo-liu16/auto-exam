"""
答案处理模块
负责处理AI答案和选项匹配
"""

from typing import List, Dict, Optional
from .doubao_api import DouBaoAPI


class AnswerHandler:
    """答案处理器，负责处理AI答案和选项匹配"""
    
    def __init__(self, browser_manager, ai_client: Optional[DouBaoAPI] = None):
        """
        初始化答案处理器
        
        Args:
            ai_client: AI客户端实例，如果为None则创建新的DouBaoAPI实例
        """
        self.driver = browser_manager.driver
        self.ai_client = ai_client if ai_client else DouBaoAPI()
    
    def get_ai_answer(self, question_text: str) -> Optional[str]:
        """
        使用AI获取答案
        
        Args:
            question_text: 格式化的题目文本
            
        Returns:
            str: AI返回的答案，如果失败返回None
        """
        try:
            answer = self.ai_client.get_answer(question_text)
            return answer
        except Exception as e:
            print(f"❌ AI获取答案失败: {e}")
            return None
    
    def match_answer_to_option(self, ai_answer: str, options: List[Dict]) -> Optional[str]:
        """
        将AI答案匹配到具体选项
        
        Args:
            ai_answer: AI返回的答案
            options: 选项列表
            
        Returns:
            str: 匹配的选项字母，如果无法匹配返回None
        """
        if not ai_answer or not options:
            return None
        
        # 清理AI答案
        cleaned_answer = ai_answer.strip().upper()
        
        # 直接匹配选项字母
        for option in options:
            if option["letter"].upper() == cleaned_answer:
                return option["letter"]
        
        # 如果直接匹配失败，尝试模糊匹配
        # 检查AI答案是否包含选项字母
        for option in options:
            if option["letter"] in cleaned_answer:
                return option["letter"]
        
        # 检查AI答案是否包含选项文本的关键词
        for option in options:
            option_text = option["text"].lower()
            answer_text = cleaned_answer.lower()
            
            # 简单的关键词匹配
            if any(keyword in answer_text for keyword in option_text.split()[:3]):
                return option["letter"]
        
        print(f"❌ 无法匹配AI答案 '{ai_answer}' 到任何选项")
        return None
    
    def select_option(self, option_letter: str, options: List[Dict], driver=None) -> bool:
        """
        根据选项字母选择对应的选项
        
        Args:
            option_letter: 选项字母
            options: 选项列表
            driver: WebDriver实例
            
        Returns:
            bool: 选择是否成功
        """
        try:
            # 使用传入的driver或实例的driver
            current_driver = driver if driver else getattr(self, 'driver', None)
            if not current_driver:
                print("❌ 没有可用的WebDriver实例")
                return False
            
            for option in options:
                if option["letter"].upper() == option_letter.upper():
                    # 使用aria-label确保准确点击
                    if option.get("aria_label"):
                        from selenium.webdriver.common.by import By
                        option_element = current_driver.find_element(
                            By.XPATH, f"//div[@aria-label='{option['aria_label']}']"
                        )
                        option_element.click()
                        print(f"✅ 已选择选项: {option_letter}")
                        return True
            
            print(f"❌ 未找到选项: {option_letter}")
            return False
            
        except Exception as e:
            print(f"❌ 选择选项失败: {e}")
            return False
    
    def process_question_answer(self, question_text: str, options: List[Dict], driver=None) -> bool:
        """
        处理单个问题的完整答题流程
        
        Args:
            question_text: 格式化的题目文本
            options: 选项列表
            driver: WebDriver实例（用于点击选项）
            
        Returns:
            bool: 答题是否成功
        """
        # 保存driver引用用于点击操作
        if driver:
            self.driver = driver
        
        # 获取AI答案
        ai_answer = self.get_ai_answer(question_text)
        if not ai_answer:
            print("❌ 无法获取AI答案")
            return False
        
        # 匹配答案到选项
        matched_option = self.match_answer_to_option(ai_answer, options)
        if not matched_option:
            print(f"❌ 无法匹配AI答案: {ai_answer}")
            return False
        
        # 选择选项
        return self.select_option(matched_option, options, driver)
