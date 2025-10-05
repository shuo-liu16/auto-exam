"""
考试控制器模块
负责协调各个模块完成完整的答题流程
"""

import time
from typing import Dict, Optional
from .browser_manager import BrowserManager
from .login_handler import LoginHandler
from .question_parser import QuestionParser
from .answer_handler import AnswerHandler
from .doubao_api import DouBaoAPI


class ExamController:
    """考试控制器，协调各个模块完成答题流程"""
    
    def __init__(self, driver_path: Optional[str] = None, ai_client: Optional[DouBaoAPI] = None):
        """
        初始化考试控制器
        
        Args:
            driver_path: ChromeDriver路径
            ai_client: AI客户端实例
        """
        # 初始化各个模块
        self.browser_manager = BrowserManager(driver_path)
        self.login_handler = LoginHandler(self.browser_manager)
        self.question_parser = QuestionParser(self.browser_manager)
        self.answer_handler = AnswerHandler(self.browser_manager, ai_client)
    
    def login(self, username: str, password: str, 
              username_field_id: str = "phone", 
              password_field_id: str = "pwd", 
              login_button_class: str = "btn-big-blue") -> bool:
        """
        登录到考试网站
        
        Args:
            username: 用户名或手机号
            password: 密码
            username_field_id: 用户名字段ID
            password_field_id: 密码字段ID
            login_button_class: 登录按钮class
            
        Returns:
            bool: 登录是否成功
        """
        return self.login_handler.login(
            username, password, username_field_id, 
            password_field_id, login_button_class
        )
    
    def open_exam_page(self, url: str) -> bool:
        """
        打开考试页面
        
        Args:
            url: 考试页面URL
            
        Returns:
            bool: 是否成功打开页面
        """
        # 智能处理入口
        if self.browser_manager.open_url(url) and self.login_handler.smart_enter_exam():
            return True
        return False
    
    def answer_single_question(self, question_index: int) -> int:
        """
        回答单个问题
        
        Args:
            question_index: 题目索引（从1开始）
            
        Returns:
            int: 答题结果
                -1: 题目不存在（答题结束）
                0: 答题失败
                1: 答题成功
        """
        print(f"\n--- 第 {question_index} 题 ---")
        
        # 获取题目信息
        question_info = self.question_parser.get_question_info(question_index)
        
        # 检查题目是否存在
        if question_info["error"] == "题目不存在" or question_info["question"] == -1:
            return -1
        
        # 检查是否获取题目失败
        if question_info["error"] or not question_info["question"]:
            print("❌ 获取题目失败")
            return 0
        
        # 格式化题目文本
        formatted_question = self.question_parser.format_question_for_ai(question_info)
        print(formatted_question)
        
        # 处理答案
        success = self.answer_handler.process_question_answer(
            formatted_question, 
            question_info["options"],
            self.browser_manager.driver
        )
        
        if success:
            print(f"✅ 第 {question_index} 题答题成功")
            return 1
        else:
            print(f"❌ 第 {question_index} 题答题失败")
            return 0
    
    def run_exam(self, start_index: int = 1, max_failures: int = 5) -> Dict:
        """
        运行完整的考试答题流程
        
        Args:
            start_index: 开始答题的题目索引
            max_failures: 最大连续失败次数
            
        Returns:
            Dict: 答题结果统计
        """
        question_index = start_index
        failure_count = 0
        success_count = 0
        
        print(f"🚀 开始答题，从第 {start_index} 题开始")
        
        while True:
            result = self.answer_single_question(question_index)
            
            if result == -1:  # 题目不存在，答题结束
                print(f"🎉 答题完成！共回答了 {question_index - 1} 题")
                break
            elif result == 1:  # 答题成功
                success_count += 1
                failure_count = 0  # 重置失败计数
                time.sleep(1)  # 短暂等待
                question_index += 1
            else:  # 答题失败
                failure_count += 1
                question_index += 1
                
                if failure_count >= max_failures:
                    print(f"❌ 连续失败 {max_failures} 次，终止答题")
                    print(f"📊 答题统计：成功 {success_count} 题，失败 {failure_count} 题")
                    break
                
                time.sleep(1)  # 短暂等待
        
        # 返回统计结果
        total_attempted = question_index - start_index
        return {
            "total_attempted": total_attempted,
            "success_count": success_count,
            "failure_count": failure_count,
            "success_rate": success_count / total_attempted if total_attempted > 0 else 0
        }
    
    def run_full_exam_flow(self, login_url: str, exam_url: str, username: str, password: str) -> Dict:
        """
        运行完整的考试流程（登录 + 答题）
        
        Args:
            login_url: 登录页面URL
            exam_url: 考试页面URL
            username: 用户名
            password: 密码
            
        Returns:
            Dict: 完整的考试结果
        """
        try:
            # 1. 打开登录页面
            print("📱 正在打开登录页面...")
            if not self.browser_manager.open_url(login_url):
                return {"error": "无法打开登录页面"}
            
            # 2. 登录
            print("🔐 正在登录...")
            if not self.login(username, password):
                return {"error": "登录失败"}
            
            # 3. 打开考试页面
            print("📝 正在打开考试页面...")
            if not self.open_exam_page(exam_url):
                return {"error": "无法打开考试页面"}
            
            # 4. 开始答题
            print("🤖 开始自动答题...")
            exam_result = self.run_exam()
            
            return {
                "status": "success",
                "exam_result": exam_result
            }
            
        except Exception as e:
            print(f"❌ 考试流程执行失败: {e}")
            return {"error": str(e)}
    
    def close(self):
        """关闭浏览器"""
        self.browser_manager.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
