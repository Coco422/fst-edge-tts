"""
OpenAI TTS API 测试脚本
"""
import requests
import json


BASE_URL = "http://localhost:8000"


def test_list_models():
    """测试列出模型"""
    print("🔍 测试列出模型...")
    response = requests.get(f"{BASE_URL}/v1/models")
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    print()


def test_list_voices():
    """测试列出语音"""
    print("🔍 测试列出语音...")
    response = requests.get(f"{BASE_URL}/v1/voices")
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    print()


def test_create_speech_openai_voice():
    """测试使用 OpenAI 风格语音生成语音"""
    print("🔍 测试生成语音（OpenAI 风格）...")
    payload = {
        "model": "tts-1",
        "input": "你好，这是使用 OpenAI API 风格的测试。",
        "voice": "nova",
        "speed": 1.0
    }
    
    response = requests.post(f"{BASE_URL}/v1/audio/speech", json=payload)
    print(f"状态码: {response.status_code}")
    print(f"Content-Type: {response.headers.get('content-type')}")
    print(f"文件大小: {len(response.content)} 字节")
    
    # 保存音频文件
    output_file = "test_openai_nova.mp3"
    with open(output_file, "wb") as f:
        f.write(response.content)
    print(f"✅ 音频已保存到: {output_file}")
    print()


def test_create_speech_edge_voice():
    """测试使用 Edge TTS 原生语音生成语音"""
    print("🔍 测试生成语音（Edge TTS 原生）...")
    payload = {
        "model": "tts-1-hd",
        "input": "这是使用 Edge TTS 原生语音的测试。",
        "voice": "zh-CN-YunxiNeural",
        "speed": 1.2
    }
    
    response = requests.post(f"{BASE_URL}/v1/audio/speech", json=payload)
    print(f"状态码: {response.status_code}")
    print(f"Content-Type: {response.headers.get('content-type')}")
    print(f"文件大小: {len(response.content)} 字节")
    
    # 保存音频文件
    output_file = "test_edge_yunxi.mp3"
    with open(output_file, "wb") as f:
        f.write(response.content)
    print(f"✅ 音频已保存到: {output_file}")
    print()


def test_speed_variations():
    """测试不同语速"""
    print("🔍 测试不同语速...")
    speeds = [0.5, 1.0, 1.5, 2.0]
    
    for speed in speeds:
        print(f"  测试语速: {speed}")
        payload = {
            "model": "tts-1",
            "input": f"这是语速 {speed} 倍的测试。",
            "voice": "alloy",
            "speed": speed
        }
        
        response = requests.post(f"{BASE_URL}/v1/audio/speech", json=payload)
        print(f"    状态码: {response.status_code}")
        print(f"    文件大小: {len(response.content)} 字节")
        
        output_file = f"test_speed_{speed}.mp3"
        with open(output_file, "wb") as f:
            f.write(response.content)
        print(f"    ✅ 保存到: {output_file}")
    print()


def test_cache():
    """测试缓存功能"""
    print("🔍 测试缓存功能...")
    payload = {
        "model": "tts-1",
        "input": "测试缓存功能",
        "voice": "nova",
        "speed": 1.0
    }
    
    # 第一次请求
    print("  第一次请求（应该生成新文件）...")
    import time
    start = time.time()
    response1 = requests.post(f"{BASE_URL}/v1/audio/speech", json=payload)
    time1 = time.time() - start
    print(f"    耗时: {time1:.2f}s")
    print(f"    文件大小: {len(response1.content)} 字节")
    
    # 第二次请求（相同参数）
    print("  第二次请求（应该使用缓存）...")
    start = time.time()
    response2 = requests.post(f"{BASE_URL}/v1/audio/speech", json=payload)
    time2 = time.time() - start
    print(f"    耗时: {time2:.2f}s")
    print(f"    文件大小: {len(response2.content)} 字节")
    
    if time2 < time1 * 0.5:
        print(f"  ✅ 缓存生效！第二次请求快了 {(time1/time2):.1f} 倍")
    else:
        print(f"  ⚠️  缓存可能未生效")
    print()


def test_openai_client_compatible():
    """测试 OpenAI Python 客户端兼容性示例"""
    print("🔍 OpenAI Python 客户端兼容性示例...")
    print("""
使用 OpenAI Python 客户端:

```python
from openai import OpenAI

client = OpenAI(
    api_key="dummy-key",  # 可以是任意值
    base_url="http://localhost:5050/v1"
)

response = client.audio.speech.create(
    model="tts-1",
    voice="nova",
    input="你好，世界！"
)

response.stream_to_file("output.mp3")
```
""")
    print()


def main():
    """运行所有测试"""
    print("=" * 50)
    print("  OpenAI TTS API 兼容性测试")
    print("=" * 50)
    print()
    
    try:
        test_list_models()
        test_list_voices()
        test_create_speech_openai_voice()
        test_create_speech_edge_voice()
        test_speed_variations()
        test_cache()
        test_openai_client_compatible()
        
        print("✅ 所有测试完成！")
        
    except requests.exceptions.ConnectionError:
        print("❌ 错误: 无法连接到服务，请确保服务已启动")
        print(f"   服务地址: {BASE_URL}")
    except Exception as e:
        print(f"❌ 错误: {str(e)}")


if __name__ == "__main__":
    main()
