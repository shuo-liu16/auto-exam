"""
主模块 - 支持多个考试的自动答题系统
"""

import json
import os
from multi_exam_manager import MultiExamManager
from src.config import DEFAULT_USERNAME, DEFAULT_PASSWORD


def main():
    """主函数 - 支持多个考试"""

    # 创建多考试管理器
    exam_manager = MultiExamManager()

    # 方式1: 从配置文件加载考试列表（推荐）
    exams_config = exam_manager.load_exams_from_config("exams_config.json")

    try:
        # 使用上下文管理器确保资源正确释放
        with exam_manager.exam_controller:
            # 运行所有考试
            success = exam_manager.run_all_exams(exams_config)

            # 导出结果
            exam_manager.export_results()

            if success:
                print("\n🎉 所有考试均已完成！")
            else:
                print("\n⚠️  部分考试未能完成，请检查日志")

    except KeyboardInterrupt:
        print("\n⏹️ 用户中断了程序")
    except Exception as e:
        print(f"❌ 程序执行出错: {e}")
    finally:
        print("🔚 程序结束")


def create_sample_config():
    """创建示例配置文件"""
    # 使用环境变量中的默认值，如果没有则使用占位符
    default_username = DEFAULT_USERNAME or "your_username_here"
    default_password = DEFAULT_PASSWORD or "your_password_here"
    print(default_username, default_password)

    sample_config = {
        "exams": [
            {
                "name": "测试1",
                "login_url": "https://passport2.chaoxing.com/login?loginType=4&newversion=true&fid=2339&newversion=true&refer=https://i.chaoxing.com",
                "exam_url": "https://mooc1.chaoxing.com/mooc-ans/mooc2/work/dowork?courseId=254752943&classId=126341408&cpi=343437456&workId=46261918&answerId=54974979&standardEnc=20aef52528becbbd827714cb01edd424&enc=719a43b3f770900860357e124d0818d5",
                "username": default_username,
                "password": default_password,
            },
            {
                "name": "测试2",
                "login_url": "https://passport2.chaoxing.com/login?loginType=4&newversion=true&fid=2339&newversion=true&refer=https://i.chaoxing.com",
                "exam_url": "https://mooc1.chaoxing.com/mooc-ans/mooc2/work/dowork?courseId=254752943&classId=126341408&cpi=343437456&workId=46261918&answerId=54974979&standardEnc=20aef52528becbbd827714cb01edd424&enc=719a43b3f770900860357e124d0818d5",
                "username": default_username,
                "password": default_password,
            },
            {
                "name": "测试3",
                "login_url": "https://passport2.chaoxing.com/login?loginType=4&newversion=true&fid=2339&newversion=true&refer=https://i.chaoxing.com",
                "exam_url": "https://mooc1.chaoxing.com/mooc-ans/mooc2/work/dowork?courseId=254752943&classId=126341408&cpi=343437456&workId=46261918&answerId=54974979&standardEnc=20aef52528becbbd827714cb01edd424&enc=719a43b3f770900860357e124d0818d5",
                "username": default_username,
                "password": default_password,
            }
        ]
    }

    try:
        with open("exams_config.json", "w", encoding="utf-8") as f:
            json.dump(sample_config, f, ensure_ascii=False, indent=2)
        print("✅ 已创建示例配置文件: exams_config.json")
        print("📝 请编辑该文件并填写实际的考试信息")
    except Exception as e:
        print(f"❌ 创建配置文件失败: {e}")


if __name__ == "__main__":
    # 检查是否需要创建示例配置文件

    if not os.path.exists("exams_config.json"):
        print("📁 未找到配置文件")
        create_sample_config()
        print("请先编辑 exams_config.json 文件，然后重新运行程序")
    else:
        # 运行主程序
        main()
