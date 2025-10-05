from src.exam_controller import ExamController
import json
import time
from typing import List, Dict, Any

class MultiExamManager:
    """多考试管理器"""
    
    def __init__(self):
        self.exam_controller = ExamController()
        self.exam_results = []
    
    def load_exams_from_config(self, config_file: str = "exams_config.json") -> List[Dict]:
        """从配置文件加载考试列表"""
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            return config.get("exams", [])
        except FileNotFoundError:
            print(f"❌ 配置文件 {config_file} 不存在")
            return []
        except json.JSONDecodeError:
            print(f"❌ 配置文件 {config_file} 格式错误")
            return []
    
    def run_single_exam(self, exam_config: Dict[str, Any]) -> Dict[str, Any]:
        """运行单个考试"""
        exam_name = exam_config.get("name", "未知考试")
        print(f"\n🎯 开始处理考试: {exam_name}")
        print("=" * 50)
        
        try:
            result = self.exam_controller.run_full_exam_flow(
                login_url=exam_config["login_url"],
                exam_url=exam_config["exam_url"],
                username=exam_config["username"],
                password=exam_config["password"]
            )
            
            # 添加考试名称到结果中
            result["exam_name"] = exam_name
            return result
            
        except Exception as e:
            print(f"❌ 考试 {exam_name} 执行出错: {e}")
            return {
                "exam_name": exam_name,
                "error": str(e),
                "success": False
            }
    
    def run_all_exams(self, exams_config: List[Dict[str, Any]]) -> bool:
        """运行所有考试"""
        if not exams_config:
            print("❌ 没有找到考试配置")
            return False
        
        print(f"📚 发现 {len(exams_config)} 个考试需要处理")
        
        success_count = 0
        for i, exam_config in enumerate(exams_config, 1):
            print(f"\n📖 进度: {i}/{len(exams_config)}")
            
            # 运行单个考试
            result = self.run_single_exam(exam_config)
            self.exam_results.append(result)
            
            # 记录成功状态
            if "error" not in result:
                success_count += 1
                print(f"✅ 考试 '{result['exam_name']}' 完成")
            else:
                print(f"❌ 考试 '{result['exam_name']}' 失败: {result['error']}")
            
            # 如果不是最后一个考试，等待一段时间再继续
            if i < len(exams_config):
                wait_time = 3
                print(f"⏳ 等待 {wait_time} 秒后开始下一个考试...")
                time.sleep(wait_time)
        
        # 输出总体统计
        self.print_summary(success_count, len(exams_config))
        return success_count == len(exams_config)
    
    def print_summary(self, success_count: int, total_count: int):
        """打印考试总结"""
        print("\n" + "=" * 60)
        print("📊 所有考试完成总结")
        print("=" * 60)
        print(f"✅ 成功: {success_count}/{total_count}")
        print(f"❌ 失败: {total_count - success_count}/{total_count}")
        print(f"📈 成功率: {success_count/total_count*100:.1f}%")
        
        # 打印每个考试的详细结果
        print("\n📋 详细结果:")
        for result in self.exam_results:
            status = "✅ 成功" if "error" not in result else "❌ 失败"
            print(f"  - {result['exam_name']}: {status}")
            
            # 如果有答题统计，显示出来
            if "exam_result" in result:
                stats = result["exam_result"]
                print(f"    答题: {stats['success_count']}/{stats['total_attempted']} "
                      f"({stats['success_rate']:.1f}%)")
    
    def export_results(self, filename: str = "exam_results.json"):
        """导出考试结果到文件"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump({
                    "summary": {
                        "total_exams": len(self.exam_results),
                        "successful_exams": len([r for r in self.exam_results if "error" not in r]),
                        "failed_exams": len([r for r in self.exam_results if "error" in r]),
                        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
                    },
                    "detailed_results": self.exam_results
                }, f, ensure_ascii=False, indent=2)
            print(f"💾 考试结果已导出到: {filename}")
        except Exception as e:
            print(f"❌ 导出结果失败: {e}")