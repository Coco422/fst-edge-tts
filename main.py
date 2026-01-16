"""
FastAPI + Edge-TTS 服务
支持透传 TTS 请求和 MD5 缓存
"""
import hashlib
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
import edge_tts

# 导入 OpenAI 兼容路由
from routers import openai_tts

# 配置
CACHE_DIR = Path("./cache")
CACHE_DIR.mkdir(exist_ok=True)

app = FastAPI(
    title="Edge-TTS Service",
    description="基于 Edge-TTS 的文本转语音服务，支持 MD5 缓存和 OpenAI API 兼容",
    version="1.0.0"
)

# 注册 OpenAI 兼容路由
app.include_router(openai_tts.router)


class TTSRequest(BaseModel):
    """TTS 请求模型"""
    text: str = Field(..., description="要转换的文本", min_length=1)
    voice: str = Field(default="zh-CN-XiaoxiaoNeural", description="语音名称")
    rate: str = Field(default="+0%", description="语速调整 (例如: +50%, -20%)")
    volume: str = Field(default="+0%", description="音量调整 (例如: +50%, -20%)")
    pitch: str = Field(default="+0Hz", description="音调调整 (例如: +50Hz, -20Hz)")


class TTSResponse(BaseModel):
    """TTS 响应模型"""
    success: bool
    message: str
    file_size: int
    cached: bool = False
    text_hash: str


def get_text_hash(text: str, voice: str, rate: str, volume: str, pitch: str) -> str:
    """
    生成文本和参数的 MD5 哈希值
    """
    content = f"{text}|{voice}|{rate}|{volume}|{pitch}"
    return hashlib.md5(content.encode('utf-8')).hexdigest()


def get_cache_path(text_hash: str) -> Path:
    """获取缓存文件路径"""
    return CACHE_DIR / f"{text_hash}.mp3"


async def generate_tts(
    text: str,
    voice: str,
    rate: str,
    volume: str,
    pitch: str,
    output_path: Path
) -> None:
    """
    使用 edge-tts 生成语音文件
    """
    communicate = edge_tts.Communicate(
        text=text,
        voice=voice,
        rate=rate,
        volume=volume,
        pitch=pitch
    )
    await communicate.save(str(output_path))


@app.get("/")
async def root():
    """根路径"""
    return {
        "service": "Edge-TTS Service",
        "version": "1.0.0",
        "endpoints": {
            "tts": "/tts (POST)",
            "voices": "/voices (GET)",
            "health": "/health (GET)"
        }
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "cache_dir": str(CACHE_DIR.absolute()),
        "cached_files": len(list(CACHE_DIR.glob("*.mp3")))
    }


@app.get("/voices")
async def list_voices():
    """
    获取可用的语音列表
    """
    try:
        voices = await edge_tts.list_voices()
        return {
            "success": True,
            "count": len(voices),
            "voices": voices
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取语音列表失败: {str(e)}")


@app.post("/tts", response_model=TTSResponse)
async def text_to_speech(request: TTSRequest):
    """
    文本转语音 API
    
    - 使用 MD5 哈希实现缓存
    - 返回生成状态和文件信息
    """
    try:
        # 生成文本哈希
        text_hash = get_text_hash(
            request.text,
            request.voice,
            request.rate,
            request.volume,
            request.pitch
        )
        
        cache_path = get_cache_path(text_hash)
        cached = False
        
        # 检查缓存
        if cache_path.exists():
            cached = True
        else:
            # 生成新的 TTS 音频
            await generate_tts(
                text=request.text,
                voice=request.voice,
                rate=request.rate,
                volume=request.volume,
                pitch=request.pitch,
                output_path=cache_path
            )
        
        # 获取文件大小
        file_size = cache_path.stat().st_size
        
        return TTSResponse(
            success=True,
            message="TTS 生成成功",
            file_size=file_size,
            cached=cached,
            text_hash=text_hash
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"TTS 生成失败: {str(e)}")


@app.post("/tts/stream")
async def text_to_speech_stream(request: TTSRequest):
    """
    文本转语音 API（流式返回音频）
    
    - 直接返回音频文件流
    - 使用缓存加速
    """
    try:
        # 生成文本哈希
        text_hash = get_text_hash(
            request.text,
            request.voice,
            request.rate,
            request.volume,
            request.pitch
        )
        
        cache_path = get_cache_path(text_hash)
        cached = cache_path.exists()
        
        # 检查缓存
        if not cached:
            # 生成新的 TTS 音频
            await generate_tts(
                text=request.text,
                voice=request.voice,
                rate=request.rate,
                volume=request.volume,
                pitch=request.pitch,
                output_path=cache_path
            )
        
        # 返回音频文件流
        return FileResponse(
            path=cache_path,
            media_type="audio/mpeg",
            filename=f"{text_hash}.mp3",
            headers={
                "X-Text-Hash": text_hash,
                "X-Cached": str(cached),
                "X-File-Size": str(cache_path.stat().st_size)
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"TTS 生成失败: {str(e)}")


@app.get("/tts/download/{text_hash}")
async def download_cached_audio(text_hash: str):
    """
    下载缓存的音频文件
    """
    cache_path = get_cache_path(text_hash)
    
    if not cache_path.exists():
        raise HTTPException(status_code=404, detail="缓存文件不存在")
    
    return FileResponse(
        path=cache_path,
        media_type="audio/mpeg",
        filename=f"{text_hash}.mp3",
        headers={
            "X-Text-Hash": text_hash,
            "X-File-Size": str(cache_path.stat().st_size)
        }
    )


@app.delete("/cache/{text_hash}")
async def delete_cache(text_hash: str):
    """
    删除指定的缓存文件
    """
    cache_path = get_cache_path(text_hash)
    
    if not cache_path.exists():
        raise HTTPException(status_code=404, detail="缓存文件不存在")
    
    cache_path.unlink()
    return {"success": True, "message": f"缓存文件 {text_hash} 已删除"}


@app.delete("/cache")
async def clear_cache():
    """
    清空所有缓存
    """
    count = 0
    for cache_file in CACHE_DIR.glob("*.mp3"):
        cache_file.unlink()
        count += 1
    
    return {"success": True, "message": f"已清空 {count} 个缓存文件"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
