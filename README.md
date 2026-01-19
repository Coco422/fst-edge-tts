# Edge-TTS FastAPI 服务

基于 FastAPI 和 edge-tts 的文本转语音服务，支持透传请求、MD5 缓存和 OpenAI API 兼容。

## 🎯 功能特性

- ✅ **OpenAI API 兼容**：完全兼容 OpenAI TTS API 规范
- ✅ **透传 TTS 请求**：接收请求后调用 edge-tts 生成语音
- ✅ **智能缓存**：使用 MD5 哈希判断文本重复，避免重复生成
- ✅ **流式返回**：支持直接返回音频文件流
- ✅ **文件下载**：通过 text_hash 下载已生成的音频
- ✅ **多语音支持**：支持 edge-tts 的所有语音
- ✅ **参数可调**：支持调整语速、音量、音调
- ✅ **Docker 优化**：充分利用缓存，快速构建

## 📁 项目结构

```
fst-edge-tts/
├── app/                        # 应用代码
│   ├── __init__.py
│   ├── main.py                 # FastAPI 主应用
│   ├── config.py               # 配置文件
│   └── routers/                # 路由模块
│       ├── __init__.py
│       └── openai_tts.py       # OpenAI 兼容 API
├── tests/                      # 测试文件
├── cache/                      # 缓存目录（运行时）
├── pyproject.toml              # uv 项目配置
├── Dockerfile                  # 优化的多阶段构建
└── docker-compose.yml          # Docker Compose 配置
```

## 🚀 快速开始

### 使用 Docker（推荐）

```bash
# 1. 拉取并运行
docker-compose up -d

# 2. 测试
curl http://localhost:5050/health
```

### 本地开发

```bash
# 使用 uv
uv sync
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# 或使用 pip
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

## 🔧 构建 Docker 镜像

```bash
# 多架构构建并推送
./build-and-push.sh

# 或本地构建
docker-compose -f docker-compose.build.yml up -d --build
```

### Docker 缓存优化

Dockerfile 采用多阶段构建，充分利用层缓存：

1. **Dependencies 阶段**：只复制 `pyproject.toml` 和 `uv.lock`，安装依赖
2. **Runtime 阶段**：复制依赖 → 复制代码

**效果**：
- 首次构建：~40-70 秒
- 代码更新（依赖未变）：~1-2 秒 ⚡

## 📖 API 文档

启动服务后访问：
- Swagger UI: http://localhost:5050/docs
- ReDoc: http://localhost:5050/redoc

## 🎨 API 端点

### OpenAI 兼容接口

#### 生成语音

**POST** `/v1/audio/speech`

```bash
curl -X POST "http://localhost:5050/v1/audio/speech" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "tts-1",
    "input": "你好，世界！",
    "voice": "nova",
    "speed": 1.0
  }' \
  --output speech.mp3
```

**支持的语音**：
- `alloy` - 男声，年轻
- `echo` - 男声，成熟
- `fable` - 女声，活泼
- `onyx` - 男声，新闻播报
- `nova` - 女声，温柔
- `shimmer` - 女声，甜美

也支持 Edge TTS 原生语音，如 `zh-CN-XiaoxiaoNeural`。

#### 列出模型

**GET** `/v1/models`

#### 列出语音

**GET** `/v1/voices`

### 原生接口

#### 生成 TTS（JSON）

**POST** `/tts`

```bash
curl -X POST "http://localhost:5050/tts" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "你好",
    "voice": "zh-CN-XiaoxiaoNeural"
  }'
```

响应：
```json
{
  "success": true,
  "message": "TTS 生成成功",
  "file_size": 28672,
  "cached": false,
  "text_hash": "abc123..."
}
```

#### 生成 TTS（流式）

**POST** `/tts/stream` - 直接返回音频文件

#### 下载缓存

**GET** `/tts/download/{text_hash}`

#### 其他端点

- **GET** `/voices` - 获取所有可用语音
- **GET** `/health` - 健康检查
- **DELETE** `/cache` - 清空缓存

## 💻 使用示例

### 使用 OpenAI Python 客户端

```python
from openai import OpenAI

client = OpenAI(
    api_key="dummy-key",
    base_url="http://localhost:5050/v1"
)

response = client.audio.speech.create(
    model="tts-1",
    voice="nova",
    input="你好，世界！"
)

response.stream_to_file("output.mp3")
```

### 使用 requests

```python
import requests

# OpenAI 风格
response = requests.post(
    "http://localhost:5050/v1/audio/speech",
    json={
        "model": "tts-1",
        "input": "你好",
        "voice": "nova"
    }
)

with open("output.mp3", "wb") as f:
    f.write(response.content)

# 原生接口
response = requests.post(
    "http://localhost:5050/tts",
    json={"text": "你好", "voice": "zh-CN-XiaoxiaoNeural"}
)
data = response.json()
print(f"Text Hash: {data['text_hash']}")
print(f"Cached: {data['cached']}")
```

## 🐳 Docker 镜像

- **镜像地址**: `hub.szmckj.cn/ray/fst-edge-tts:latest`
- **支持架构**: AMD64 (x86_64) 和 ARM64
- **基础镜像**: Python 3.12 slim
- **镜像大小**: ~200-300MB

## ⚙️ 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `HOST` | 0.0.0.0 | 服务监听地址 |
| `PORT` | 8000 | 服务端口 |
| `CACHE_DIR` | /app/cache | 缓存目录 |
| `DEFAULT_VOICE` | zh-CN-XiaoxiaoNeural | 默认语音 |

## 🔍 缓存机制

- 使用 MD5 哈希（文本 + 语音 + 参数）
- 相同输入直接返回缓存
- 对用户完全透明
- 可通过 API 清空缓存

## 📝 常用中文语音

- `zh-CN-XiaoxiaoNeural` - 晓晓（女声，温柔）
- `zh-CN-YunxiNeural` - 云希（男声，年轻）
- `zh-CN-YunjianNeural` - 云健（男声，成熟）
- `zh-CN-XiaoyiNeural` - 晓伊（女声，活泼）
- `zh-CN-YunyangNeural` - 云扬（男声，新闻播报）

更多语音请访问 `/voices` 或 `/v1/voices` 端点。

## 🚨 注意事项

1. 首次使用某个语音时，edge-tts 会自动下载资源
2. 确保有足够的磁盘空间用于缓存
3. 建议定期清理缓存（`DELETE /cache`）
4. 服务需要网络连接才能使用 edge-tts

## 📄 许可证

MIT License
