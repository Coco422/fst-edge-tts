#!/bin/bash

# Docker 镜像构建和推送脚本
# 支持多架构构建 (ARM64 和 AMD64)

set -e

# 配置
REGISTRY="hub.szmckj.cn"
PROJECT="ray"
IMAGE_NAME="fst-edge-tts"
VERSION="latest"
FULL_IMAGE_NAME="${REGISTRY}/${PROJECT}/${IMAGE_NAME}:${VERSION}"

echo "======================================"
echo "  Docker 多架构镜像构建和推送"
echo "======================================"
echo ""
echo "镜像仓库: ${REGISTRY}"
echo "镜像名称: ${IMAGE_NAME}"
echo "镜像版本: ${VERSION}"
echo "完整名称: ${FULL_IMAGE_NAME}"
echo ""

# 检查是否已登录
echo "📝 步骤 1: 检查 Docker 登录状态..."
if ! docker info 2>/dev/null | grep -q "Username"; then
    echo "⚠️  未登录到 Docker 仓库，请先登录："
    echo "   docker login ${REGISTRY}"
    echo ""
    read -p "是否现在登录? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        docker login ${REGISTRY}
    else
        echo "❌ 取消构建"
        exit 1
    fi
fi
echo "✅ Docker 已就绪"
echo ""

# 检查 buildx 是否可用
echo "📝 步骤 2: 检查 Docker Buildx..."
if ! command -v docker-buildx &> /dev/null && ! docker buildx version &> /dev/null 2>&1; then
    echo "❌ Docker Buildx 不可用"
    echo ""
    echo "请选择以下方案之一："
    echo ""
    echo "方案 1: 安装/修复 Docker Buildx"
    echo "  brew install docker-buildx"
    echo "  mkdir -p ~/.docker/cli-plugins"
    echo "  ln -sfn /opt/homebrew/opt/docker-buildx/bin/docker-buildx ~/.docker/cli-plugins/docker-buildx"
    echo ""
    echo "方案 2: 使用快速构建脚本（推荐）"
    echo "  ./quick-build.sh"
    echo ""
    echo "方案 3: 使用单架构构建脚本"
    echo "  ./build-single.sh"
    echo ""
    exit 1
fi

# 创建并使用 buildx builder
echo "设置 Docker Buildx..."
if ! docker buildx inspect multiarch-builder > /dev/null 2>&1; then
    echo "创建新的 builder..."
    docker buildx create --name multiarch-builder --use --driver docker-container
else
    echo "使用现有的 builder..."
    docker buildx use multiarch-builder
fi
echo "启动 builder..."
docker buildx inspect --bootstrap > /dev/null 2>&1
echo "✅ Buildx 配置完成"
echo ""

# 构建并推送多架构镜像
echo "📝 步骤 3: 构建并推送多架构镜像..."
echo "支持架构: linux/amd64, linux/arm64"
echo ""

docker buildx build \
    --platform linux/amd64,linux/arm64 \
    --tag ${FULL_IMAGE_NAME} \
    --push \
    .

echo ""
echo "✅ 镜像构建和推送完成！"
echo ""
echo "======================================"
echo "  镜像信息"
echo "======================================"
echo "镜像地址: ${FULL_IMAGE_NAME}"
echo "支持架构: linux/amd64, linux/arm64"
echo ""
echo "使用方法："
echo "  docker pull ${FULL_IMAGE_NAME}"
echo "  docker run -d -p 5050:8000 ${FULL_IMAGE_NAME}"
echo ""
