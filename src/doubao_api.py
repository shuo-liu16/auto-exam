import openai
import time
import random
from collections import OrderedDict
from typing import Optional
from .config import (
    DOUBAO_API_KEY,
    DOUBAO_API_URL,
    DOUBAO_MODEL,
    API_TIMEOUT,
    MAX_TOKENS,
    ENABLE_LOGGING
)


class DouBaoAPI:
    """使用OpenAI SDK调用豆包 API 的封装，带缓存、重试与可选日志。"""

    def __init__(
        self,
        api_key: str = DOUBAO_API_KEY,
        api_url: str = DOUBAO_API_URL,
        model: str = DOUBAO_MODEL,
        timeout: int = API_TIMEOUT,
        max_tokens: int = MAX_TOKENS,
        cache_size: int = 128,
        enable_logging: bool = ENABLE_LOGGING,
    ):
        self.api_key = api_key
        self.api_url = api_url
        self.model = model
        self.timeout = timeout
        self.max_tokens = max_tokens
        self.enable_logging = enable_logging
        self._cache: OrderedDict[str, str] = OrderedDict()

        # 配置OpenAI客户端
        self.client = openai.OpenAI(
            api_key=self.api_key,
            base_url=self.api_url,  # 使用豆包的API端点
        )

    def get_answer(self, question: str) -> Optional[str]:
        """
        使用OpenAI SDK调用豆包API获取答案

        Args:
            question: 问题文本

        Returns:
            答案文本或None
        """
        if self.enable_logging:
            print("🤖 正在向豆包AI请求答案...")

        # 规范化输入并做简单去噪，避免重复调用
        normalized_q = self._normalize_question(question)
        cached = self._get_from_cache(normalized_q)
        if cached is not None:
            if self.enable_logging:
                print("🗃️ 命中缓存，直接返回答案")
            return cached

        # 构建优化的提示词，让AI直接给出简洁答案（并对输入做长度裁剪）
        trimmed_question = self._trim_for_prompt(normalized_q)
        optimized_prompt = (
            "请直接回答以下问题的答案，尽量简洁：\n\n"
            f"{trimmed_question}\n\n"
            "如果是选择题，请直接给出选项字母（如A、B、C、D）或答案内容，不要解释。\n"
            "如果是填空题，请直接给出填空内容。\n"
            '如果是判断题，请直接回答"A"或"B"。'
        )

        # 带指数退避的重试
        max_attempts = 3
        for attempt in range(1, max_attempts + 1):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": optimized_prompt}],
                    max_tokens=self.max_tokens,
                    temperature=0.1,
                )

                # 安全地处理可能为None的响应内容
                if (
                    response.choices
                    and response.choices[0].message
                    and response.choices[0].message.content is not None
                ):

                    answer = response.choices[0].message.content.strip()
                    if self.enable_logging:
                        print(f"✅ 收到答案: {answer}")
                    self._save_to_cache(normalized_q, answer)
                    return answer
                else:
                    if self.enable_logging:
                        print("❌ API返回了空答案")
                    return None

            except openai.APIConnectionError as e:
                if self.enable_logging:
                    print(f"❌ 网络连接错误: {e}")
            except openai.RateLimitError as e:
                if self.enable_logging:
                    print(f"❌ 请求频率超限: {e}")
            except openai.APIStatusError as e:
                if self.enable_logging:
                    print(f"❌ API返回错误状态: {e.status_code} - {e.response}")
            except Exception as e:
                if self.enable_logging:
                    print(f"❌ 未知错误: {e}")

            # 退避等待
            if attempt < max_attempts:
                sleep_s = (0.5 * (2 ** (attempt - 1))) + random.uniform(0, 0.2)
                if self.enable_logging:
                    print(
                        f"⏳ 重试第 {attempt + 1}/{max_attempts} 次前等待 {sleep_s:.2f}s ..."
                    )
                time.sleep(sleep_s)

        # 最终失败
        if self.enable_logging:
            print("❌ 多次重试后仍然失败")
        return None

    def test_connection(self) -> bool:
        """
        测试与豆包API的连接

        Returns:
            bool: 连接是否成功
        """
        try:
            # 发送一个简单的测试请求
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "请回复'连接成功'"}],
            )

            # 安全地处理响应
            if (
                response.choices
                and response.choices[0].message
                and response.choices[0].message.content is not None
            ):

                success = "连接成功" in response.choices[0].message.content.strip()
                if self.enable_logging:
                    if success:
                        print("✅ 豆包API连接测试成功")
                    else:
                        print("❌ 豆包API连接测试失败")
                return success
            else:
                if self.enable_logging:
                    print("❌ 豆包API连接测试失败：收到空响应")
                return False

        except Exception as e:
            if self.enable_logging:
                print(f"❌ 豆包API连接测试失败: {e}")
            return False

    # ---------- 内部工具方法 ----------
    def _normalize_question(self, text: str) -> str:
        # 基本归一化：去首尾空白、多空白折叠、小写化
        collapsed = " ".join(text.strip().split())
        return collapsed

    def _trim_for_prompt(self, text: str, max_chars: int = 2000) -> str:
        # 简单按字符裁剪，避免超长输入；必要时可替换为 token 级裁剪
        return text if len(text) <= max_chars else text[:max_chars]

    def _get_from_cache(self, key: str) -> Optional[str]:
        if key in self._cache:
            # LRU: move to end
            self._cache.move_to_end(key)
            return self._cache[key]
        return None

    def _save_to_cache(self, key: str, value: str) -> None:
        self._cache[key] = value
        self._cache.move_to_end(key)
        # 控制缓存大小
        while len(self._cache) > 128:
            self._cache.popitem(last=False)


# 使用示例
if __name__ == "__main__":
    # 测试API连接
    question = """
            1. (单选题)
            在小程序的一个页面wxml文件中，有下面的页面内容：

            <view data-index="0" bindtap="taphandler">软件学院</view>

            则在点击事件的事件处理函数taphandler中，下面哪一个能利用事件对象e获取到view元素上自定义的属性值0？（     ）

            A. e.currentTarget.index
            B. e.detail.value
            C. e.target.dataset.index
            D. e.target.index
            2. (单选题)下列关于wx.request()方法说法不正确的是（  ）。
            A. 小程序提供的用于发起网络请求的 API
            B. 可以进行get和post请求
            C. 对于正式上线的小程序，必须为 https 协议，不支持 http 协议
            D. 不存在跨域的问题，因此可以向任意服务器发起请求
    """
    api = DouBaoAPI()
    if api.test_connection():
        # 测试获取答案
        answer = api.get_answer(question)
        print(f"问题: {question}")
        print(f"答案: {answer}")
