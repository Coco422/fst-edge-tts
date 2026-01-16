# Edge-TTS FastAPI 服务

基于 FastAPI 和 edge-tts 的文本转语音服务，支持透传请求、MD5 缓存和文件存储功能。

## 功能特性

- ✅ **透传 TTS 请求**：接收请求后调用 edge-tts 生成语音
- ✅ **智能缓存**：使用 MD5 哈希判断文本重复，避免重复生成
- ✅ **流式返回**：支持直接返回音频文件流
- ✅ **文件下载**：通过 text_hash 下载已生成的音频
- ✅ **多语音支持**：支持 edge-tts 的所有语音
- ✅ **参数可调**：支持调整语速、音量、音调

## 快速开始

### 方式 1: 使用 Docker（推荐）

```bash
# 构建并启动服务
make build
make run

# 或使用 docker-compose
docker-compose up -d
```

### 方式 2: 使用 uv（本地开发）

```bash
# 安装依赖
uv sync

# 启动服务
uv run uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 方式 3: 传统方式

```bash
# 安装依赖
pip install -r requirements.txt

# 启动服务
python main.py
# 或
./start.sh
```

服务将在 `http://localhost:8000` 启动。

## API 文档

启动服务后，访问以下地址查看交互式 API 文档：

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API 端点

### 1. 生成 TTS（JSON 响应）

**POST** `/tts`

```bash
curl -X POST "http://localhost:8000/tts" \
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
curl -X POST "http://localhost:8000/tts/stream" \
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
curl "http://localhost:8000/voices"
```

### 4. 下载缓存的音频

**GET** `/tts/download/{text_hash}`

```bash
curl "http://localhost:8000/tts/download/abc123..." --output audio.mp3
```

### 5. 健康检查

**GET** `/health`

```bash
curl "http://localhost:8000/health"
```

### 6. 清空缓存

**DELETE** `/cache`

```bash
curl -X DELETE "http://localhost:8000/cache"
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
├── requirements.txt         # Python 依赖（传统方式）
├── pyproject.toml           # uv 项目配置
├── uv.lock                  # uv 依赖锁定文件
├── Dockerfile               # 生产环境 Docker 镜像
├── Dockerfile.dev           # 开发环境 Docker 镜像
├── docker-compose.yml       # Docker Compose 配置
├── docker-compose.dev.yml   # 开发环境 Compose 配置
├── .dockerignore            # Docker 忽略文件
├── .gitignore               # Git 忽略文件
├── Makefile                 # Make 命令
├── README.md                # 说明文档
├── start.sh                 # 启动脚本
├── test_api.py              # API 测试脚本
└── cache/                   # 缓存目录（自动创建）
```

## Docker 使用

### 使用 Make 命令（推荐）

```bash
# 查看所有可用命令
make help

# 构建镜像
make build

# 启动生产环境
make run

# 启动开发环境（支持热重载）
make dev

# 查看日志
make logs

# 停止服务
make stop

# 清理所有容器和镜像
make clean

# 进入容器 shell
make shell

# 查看健康状态
make health
```

### 使用 Docker Compose

```bash
# 生产环境
docker-compose up -d              # 启动
docker-compose logs -f            # 查看日志
docker-compose down               # 停止

# 开发环境（支持热重载）
docker-compose -f docker-compose.dev.yml up
```

### Docker 特性

- ✅ **多阶段构建**：优化镜像大小
- ✅ **使用 uv**：快速依赖安装
- ✅ **非 root 用户**：安全运行
- ✅ **健康检查**：自动监控服务状态
- ✅ **持久化存储**：缓存目录挂载
- ✅ **开发模式**：支持代码热重载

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

```python
import requests

# 方式 1: 生成 TTS（JSON 响应）
response = requests.post(
    "http://localhost:8000/tts",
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
audio_response = requests.get(f"http://localhost:8000/tts/download/{text_hash}")
with open("output.mp3", "wb") as f:
    f.write(audio_response.content)

# 方式 3: 直接流式获取
stream_response = requests.post(
    "http://localhost:8000/tts/stream",
    json={
        "text": "你好，世界！",
        "voice": "zh-CN-XiaoxiaoNeural"
    }
)
with open("output2.mp3", "wb") as f:
    f.write(stream_response.content)
```

## 注意事项

1. 首次使用某个语音时，edge-tts 会自动下载相关资源
2. 确保有足够的磁盘空间用于缓存
3. 建议定期清理缓存（使用 `DELETE /cache` 接口）
4. 服务需要网络连接才能使用 edge-tts

## 许可证

MIT License
