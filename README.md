# Edge-TTS FastAPI 服务

基于 FastAPI 和 edge-tts 的文本转语音服务，支持透传请求、MD5 缓存和文件下载功能。

## 功能特性

- ✅ **OpenAI API 兼容**：完全兼容 OpenAI TTS API 规范
- ✅ **透传 TTS 请求**：接收请求后调用 edge-tts 生成语音
- ✅ **智能缓存**：使用 MD5 哈希判断文本重复，避免重复生成
- ✅ **流式返回**：支持直接返回音频文件流
- ✅ **文件下载**：通过 text_hash 下载已生成的音频
- ✅ **多语音支持**：支持 edge-tts 的所有语音
- ✅ **参数可调**：支持调整语速、音量、音调

## 快速开始

### 使用 Docker（推荐）

```bash
# 1. 登录到私有仓库
docker login hub.szmckj.cn

# 2. 拉取并运行
docker-compose up -d

# 或直接运行
docker run -d \
  --name fst-edge-tts \
  -p 5050:8000 \
  -v ./cache:/app/cache \
  hub.szmckj.cn/ray/fst-edge-tts:latest
```

### 本地开发

```bash
# 使用 uv
uv sync
uv run uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# 或使用 pip
pip install -r requirements.txt
python main.py
```

服务将在 `http://localhost:5050` 启动（Docker）或 `http://localhost:8000`（本地）。

## 构建 Docker 镜像

```bash
# 多架构构建（ARM64 + AMD64）
./build-and-push.sh

# 或手动构建
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  --tag hub.szmckj.cn/ray/fst-edge-tts:latest \
  --push \
  .
```

## API 文档

启动服务后，访问以下地址查看交互式 API 文档：

- Swagger UI: http://localhost:5050/docs
- ReDoc: http://localhost:5050/redoc

## API 端点

### OpenAI 兼容接口

#### 1. 生成语音（OpenAI 风格）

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

支持的语音：
- `alloy` - 男声，年轻
- `echo` - 男声，成熟
- `fable` - 女声，活泼
- `onyx` - 男声，新闻播报
- `nova` - 女声，温柔
- `shimmer` - 女声，甜美

也支持直接使用 Edge TTS 语音名称，如 `zh-CN-XiaoxiaoNeural`。

#### 2. 列出模型

**GET** `/v1/models`

```bash
curl "http://localhost:5050/v1/models"
```

#### 3. 列出语音

**GET** `/v1/voices`

```bash
curl "http://localhost:5050/v1/voices"
```

### 原生接口

#### 1. 生成 TTS（JSON 响应）

**POST** `/tts`

```bash
curl -X POST "http://localhost:5050/tts" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "你好，这是一个测试",
    "voice": "zh-CN-XiaoxiaoNeural",
    "rate": "+0%",
    "volume": "+0%",
    "pitch": "+0Hz"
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

### 2. 生成 TTS（流式返回音频）

**POST** `/tts/stream`

```bash
curl -X POST "http://localhost:5050/tts/stream" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "你好，这是一个测试",
    "voice": "zh-CN-XiaoxiaoNeural"
  }' \
  --output output.mp3
```

### 3. 获取可用语音列表

**GET** `/voices`

```bash
curl "http://localhost:5050/voices"
```

### 4. 下载缓存的音频

**GET** `/tts/download/{text_hash}`

```bash
curl "http://localhost:5050/tts/download/abc123..." --output audio.mp3
```

### 5. 健康检查

**GET** `/health`

```bash
curl "http://localhost:5050/health"
```

### 6. 清空缓存

**DELETE** `/cache`

```bash
curl -X DELETE "http://localhost:5050/cache"
```

## 请求参数说明

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| text | string | 是 | - | 要转换的文本 |
| voice | string | 否 | zh-CN-XiaoxiaoNeural | 语音名称 |
| rate | string | 否 | +0% | 语速调整（-50% 到 +100%） |
| volume | string | 否 | +0% | 音量调整（-50% 到 +100%） |
| pitch | string | 否 | +0Hz | 音调调整（-50Hz 到 +50Hz） |

## 常用中文语音

- `zh-CN-XiaoxiaoNeural` - 晓晓（女声，温柔）
- `zh-CN-YunxiNeural` - 云希（男声，年轻）
- `zh-CN-YunjianNeural` - 云健（男声，成熟）
- `zh-CN-XiaoyiNeural` - 晓伊（女声，活泼）
- `zh-CN-YunyangNeural` - 云扬（男声，新闻播报）
- `zh-CN-XiaochenNeural` - 晓辰（女声，甜美）
- `zh-CN-XiaohanNeural` - 晓涵（女声，亲切）
- `zh-CN-XiaomengNeural` - 晓梦（女声，可爱）
- `zh-CN-XiaomoNeural` - 晓墨（女声，知性）
- `zh-CN-XiaoqiuNeural` - 晓秋（女声，温暖）

使用 `/voices` 端点查看完整语音列表。

## 目录结构

```
fst-edge-tts/
├── main.py                  # 主服务文件
├── config.py                # 配置文件
├── requirements.txt         # Python 依赖
├── pyproject.toml           # uv 项目配置
├── uv.lock                  # uv 依赖锁定文件
├── Dockerfile               # Docker 镜像
├── docker-compose.yml       # Docker Compose 配置
├── docker-compose.build.yml # 本地构建配置
├── build-and-push.sh        # 构建推送脚本
├── .dockerignore            # Docker 忽略文件
├── .gitignore               # Git 忽略文件
├── README.md                # 说明文档
└── cache/                   # 缓存目录（自动创建）
```

## 缓存机制

服务使用 MD5 哈希来判断文本和参数是否重复：

- 哈希计算包含：文本内容、语音、语速、音量、音调
- 相同的输入会直接返回缓存的音频文件
- 缓存文件存储在 `cache/` 目录
- 可通过 API 清空缓存

## 文件下载

通过 `/tts/download/{text_hash}` 端点下载已生成的音频：

- 使用 `/tts` 接口返回的 `text_hash` 进行下载
- 支持断点续传
- 返回 MP3 格式音频文件

## Python 调用示例

### 使用 OpenAI Python 客户端（推荐）

```python
from openai import OpenAI

# 配置客户端指向本地服务
client = OpenAI(
    api_key="dummy-key",  # 可以是任意值
    base_url="http://localhost:5050/v1"
)

# 生成语音
response = client.audio.speech.create(
    model="tts-1",
    voice="nova",
    input="你好，世界！这是使用 OpenAI 客户端的测试。",
    speed=1.0
)

# 保存到文件
response.stream_to_file("output.mp3")
```

### 使用 requests 库

```python
import requests

# 方式 1: 生成 TTS（JSON 响应）
response = requests.post(
    "http://localhost:5050/tts",
    json={
        "text": "你好，世界！",
        "voice": "zh-CN-XiaoxiaoNeural",
        "rate": "+20%"
    }
)
data = response.json()
print(f"Text Hash: {data['text_hash']}")
print(f"File Size: {data['file_size']} bytes")
print(f"Cached: {data['cached']}")

# 方式 2: 下载音频文件
text_hash = data['text_hash']
audio_response = requests.get(f"http://localhost:5050/tts/download/{text_hash}")
with open("output.mp3", "wb") as f:
    f.write(audio_response.content)

# 方式 3: 直接流式获取
stream_response = requests.post(
    "http://localhost:5050/tts/stream",
    json={
        "text": "你好，世界！",
        "voice": "zh-CN-XiaoxiaoNeural"
    }
)
with open("output2.mp3", "wb") as f:
    f.write(stream_response.content)
```

## Docker 镜像信息

- **镜像地址**: `hub.szmckj.cn/ray/fst-edge-tts:latest`
- **支持架构**: AMD64 (x86_64) 和 ARM64
- **基础镜像**: Python 3.12 slim
- **预计大小**: ~200-300MB（压缩后）

## 注意事项

1. 首次使用某个语音时，edge-tts 会自动下载相关资源
2. 确保有足够的磁盘空间用于缓存
3. 建议定期清理缓存（使用 `DELETE /cache` 接口）
4. 服务需要网络连接才能使用 edge-tts

## 许可证

MIT License
