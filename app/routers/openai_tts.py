"""
OpenAI TTS API 兼容接口
符合 OpenAI TTS API 规范
"""
import hashlib
from pathlib import Path
from typing import Literal
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
import edge_tts

# 配置
CACHE_DIR = Path("./cache")
CACHE_DIR.mkdir(exist_ok=True)

router = APIRouter(prefix="/v1", tags=["OpenAI Compatible"])


class OpenAITTSRequest(BaseModel):
    """OpenAI TTS API 请求模型"""
    model: Literal["tts-1", "tts-1-hd"] = Field(
        default="tts-1",
        description="TTS 模型，tts-1 为标准质量，tts-1-hd 为高清质量"
    )
    input: str = Field(
        ...,
        description="要转换为语音的文本",
        min_length=1,
        max_length=4096
    )
    voice: Literal[
        "alloy", "echo", "fable", "onyx", "nova", "shimmer",
        "zh-CN-XiaoxiaoNeural", "zh-CN-YunxiNeural", "zh-CN-YunjianNeural",
        "zh-CN-XiaoyiNeural", "zh-CN-YunyangNeural"
    ] = Field(
        default="alloy",
        description="语音选择"
    )
    response_format: Literal["mp3", "opus", "aac", "flac"] = Field(
        default="mp3",
        description="音频格式"
    )
    speed: float = Field(
        default=1.0,
        ge=0.25,
        le=4.0,
        description="语速，范围 0.25 到 4.0"
    )


# OpenAI 语音映射到 Edge TTS 语音
VOICE_MAPPING = {
    "alloy": "zh-CN-YunxiNeural",        # 男声，年轻
    "echo": "zh-CN-YunjianNeural",       # 男声，成熟
    "fable": "zh-CN-XiaoyiNeural",       # 女声，活泼
    "onyx": "zh-CN-YunyangNeural",       # 男声，新闻播报
    "nova": "zh-CN-XiaoxiaoNeural",      # 女声，温柔
    "shimmer": "zh-CN-XiaochenNeural",   # 女声，甜美
    # 直接支持 Edge TTS 语音
    "zh-CN-XiaoxiaoNeural": "zh-CN-XiaoxiaoNeural",
    "zh-CN-YunxiNeural": "zh-CN-YunxiNeural",
    "zh-CN-YunjianNeural": "zh-CN-YunjianNeural",
    "zh-CN-XiaoyiNeural": "zh-CN-XiaoyiNeural",
    "zh-CN-YunyangNeural": "zh-CN-YunyangNeural",
}


def speed_to_rate(speed: float) -> str:
    """
    将 OpenAI 的 speed 参数转换为 Edge TTS 的 rate 参数
    speed: 0.25 - 4.0
    rate: -50% - +300%
    """
    # speed 1.0 对应 rate +0%
    # speed 0.25 对应 rate -75%
    # speed 4.0 对应 rate +300%
    percentage = (speed - 1.0) * 100
    if percentage >= 0:
        return f"+{int(percentage)}%"
    else:
        return f"{int(percentage)}%"


def get_text_hash(text: str, voice: str, rate: str) -> str:
    """生成文本和参数的 MD5 哈希值"""
    content = f"{text}|{voice}|{rate}"
    return hashlib.md5(content.encode('utf-8')).hexdigest()


def get_cache_path(text_hash: str) -> Path:
    """获取缓存文件路径"""
    return CACHE_DIR / f"{text_hash}.mp3"


async def generate_tts(text: str, voice: str, rate: str, output_path: Path) -> None:
    """使用 edge-tts 生成语音文件"""
    communicate = edge_tts.Communicate(
        text=text,
        voice=voice,
        rate=rate
    )
    await communicate.save(str(output_path))


@router.post("/audio/speech")
async def create_speech(request: OpenAITTSRequest):
    """
    OpenAI TTS API 兼容接口
    
    生成语音音频，符合 OpenAI TTS API 规范
    
    - **model**: TTS 模型 (tts-1 或 tts-1-hd)
    - **input**: 要转换的文本
    - **voice**: 语音选择
    - **response_format**: 音频格式 (目前仅支持 mp3)
    - **speed**: 语速 (0.25 - 4.0)
    
    返回音频文件流
    """
    try:
        # 检查音频格式支持
        if request.response_format != "mp3":
            raise HTTPException(
                status_code=400,
                detail=f"不支持的音频格式: {request.response_format}，目前仅支持 mp3"
            )
        
        # 映射语音
        edge_voice = VOICE_MAPPING.get(request.voice, "zh-CN-XiaoxiaoNeural")
        
        # 转换语速
        rate = speed_to_rate(request.speed)
        
        # 生成缓存键
        text_hash = get_text_hash(request.input, edge_voice, rate)
        cache_path = get_cache_path(text_hash)
        
        # 检查缓存
        if not cache_path.exists():
            # 生成新的 TTS 音频
            await generate_tts(
                text=request.input,
                voice=edge_voice,
                rate=rate,
                output_path=cache_path
            )
        
        # 返回音频文件流
        return FileResponse(
            path=cache_path,
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": f'attachment; filename="speech.mp3"',
                "X-Model": request.model,
                "X-Voice": request.voice,
                "X-Speed": str(request.speed)
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"TTS 生成失败: {str(e)}")


@router.get("/models")
async def list_models():
    """
    列出可用的 TTS 模型
    
    符合 OpenAI API 规范
    """
    return {
        "object": "list",
        "data": [
            {
                "id": "tts-1",
                "object": "model",
                "created": 1699046015,
                "owned_by": "openai-internal"
            },
            {
                "id": "tts-1-hd",
                "object": "model",
                "created": 1699046015,
                "owned_by": "openai-internal"
            }
        ]
    }


@router.get("/voices")
async def list_voices():
    """
    列出可用的语音
    
    返回 OpenAI 风格的语音和 Edge TTS 原生语音
    """
    return {
        "voices": {
            "openai_compatible": [
                {
                    "id": "alloy",
                    "name": "Alloy",
                    "description": "男声，年轻",
                    "mapped_to": "zh-CN-YunxiNeural"
                },
                {
                    "id": "echo",
                    "name": "Echo",
                    "description": "男声，成熟",
                    "mapped_to": "zh-CN-YunjianNeural"
                },
                {
                    "id": "fable",
                    "name": "Fable",
                    "description": "女声，活泼",
                    "mapped_to": "zh-CN-XiaoyiNeural"
                },
                {
                    "id": "onyx",
                    "name": "Onyx",
                    "description": "男声，新闻播报",
                    "mapped_to": "zh-CN-YunyangNeural"
                },
                {
                    "id": "nova",
                    "name": "Nova",
                    "description": "女声，温柔",
                    "mapped_to": "zh-CN-XiaoxiaoNeural"
                },
                {
                    "id": "shimmer",
                    "name": "Shimmer",
                    "description": "女声，甜美",
                    "mapped_to": "zh-CN-XiaochenNeural"
                }
            ],
            "edge_tts_native": [
                "zh-CN-XiaoxiaoNeural",
                "zh-CN-YunxiNeural",
                "zh-CN-YunjianNeural",
                "zh-CN-XiaoyiNeural",
                "zh-CN-YunyangNeural"
            ]
        }
    }
