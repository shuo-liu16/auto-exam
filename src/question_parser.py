"""
题目解析模块
负责获取和解析题目及选项
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from typing import List, Dict


class QuestionParser:
    """题目解析器，负责获取和解析题目及选项"""
    
    def __init__(self, browser_manager):
        """
        初始化题目解析器
        
        Args:
            browser_manager: BrowserManager实例
        """
        self.browser_manager = browser_manager
        self.driver = browser_manager.driver
        self.wait = browser_manager.wait
    
    def get_question_text(self, question_index: int):
        """
        根据索引获取题目文本
        
        Args:
            question_index: 题目索引（从1开始）
            
        Returns:
            str: 题目文本，如果获取失败返回None，如果题目不存在返回-1
        """
        try:
            if self.wait is None:
                print("❌ WebDriverWait未初始化")
                return None
            
            question_element = self.wait.until(
                EC.presence_of_element_located(
                    (By.XPATH, f"//div[contains(@aria-label, '题目 {question_index}.')]")
                )
            )
            
            question_text_element = question_element.find_element(By.TAG_NAME, "h3")
            question_text = question_text_element.text
            return question_text
            
        except TimeoutException:
            return -1  # 表示题目不存在
        except Exception as e:
            print(f"❌ 获取题目失败: {e}")
            return None
    
    def get_question_options(self, question_index: int) -> List[Dict]:
        """
        获取指定题目的选项
        
        Args:
            question_index: 题目索引（从1开始）
            
        Returns:
            List[Dict]: 选项列表，每个选项包含element、letter、text、aria_label
        """
        try:
            if self.wait is None:
                print("❌ WebDriverWait未初始化")
                return []
            
            # 定位当前题目的选项区域
            question_element = self.wait.until(
                EC.presence_of_element_located(
                    (By.XPATH, f"//div[contains(@aria-label, '题目 {question_index}.')]")
                )
            )
            
            options_container = question_element.find_element(
                By.CLASS_NAME, "stem_answer"
            )
            option_elements = options_container.find_elements(
                By.CSS_SELECTOR, ".answerBg"
            )
            
            options = []
            for opt in option_elements:
                try:
                    # 获取选项字母（A、B、C、D）
                    option_letter = opt.find_element(By.CSS_SELECTOR, ".num_option").text
                    # 获取选项文本内容
                    option_text = opt.find_element(By.CSS_SELECTOR, ".answer_p").text.strip()
                    
                    options.append({
                        "element": opt,
                        "letter": option_letter,
                        "text": option_text,
                        "aria_label": opt.get_attribute("aria-label"),
                    })
                except Exception as e:
                    print(f"❌ 解析选项失败: {e}")
                    continue
            
            return options
            
        except Exception as e:
            print(f"❌ 获取选项失败: {e}")
            return []
    
    def get_question_info(self, question_index: int) -> Dict:
        """
        获取完整的题目信息（题目文本和选项）
        
        Args:
            question_index: 题目索引（从1开始）
            
        Returns:
            Dict: 包含题目文本和选项的字典
        """
        question_text = self.get_question_text(question_index)
        
        if question_text is None:
            return {"question": None, "options": [], "error": "获取题目失败"}
        elif question_text == -1:
            return {"question": -1, "options": [], "error": "题目不存在"}
        
        options = self.get_question_options(question_index)
        
        return {
            "question": question_text,
            "options": options,
            "error": None
        }
    
    def format_question_for_ai(self, question_info: Dict) -> str:
        """
        将题目信息格式化为AI可理解的文本
        
        Args:
            question_info: 题目信息字典
            
        Returns:
            str: 格式化后的题目文本
        """
        if question_info["error"] or not question_info["question"]:
            return ""
        
        formatted_text = f"📝 题目: {question_info['question']}\n"
        
        for option in question_info["options"]:
            formatted_text += f"  选项 {option['letter']}: {option['text']}\n"
        
        return formatted_text
