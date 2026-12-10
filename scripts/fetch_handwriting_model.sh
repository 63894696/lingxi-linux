#!/usr/bin/env bash
# 下载手写识别模型到 assets/hand（MIT 许可 ximeiorg/ochwpro，int8 ONNX 2.2MB）。
# 与安卓端 prisir_android_ime/fetch_handwriting_model.sh 同一 ModelScope 源。
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ASSETS="$ROOT/assets/hand"
BASE="https://www.modelscope.cn/api/v1/models/bikeand/ochwpro/repo?Revision=master&FilePath"

mkdir -p "$ASSETS"
if [ -f "$ASSETS/ochwpro.onnx" ] && [ -f "$ASSETS/char_index.json" ]; then
  echo "[fetch] 手写模型已存在，跳过"
  exit 0
fi

echo "=== 下载 ochwpro int8 模型（约 2.2MB）+ 字符表（51KB）==="
curl -sSL --retry 3 --noproxy '*' -o "$ASSETS/ochwpro.onnx" "${BASE}=ochwpro-int8.onnx"
curl -sSL --retry 3 --noproxy '*' -o "$ASSETS/char_index.json" "${BASE}=char_index.json"

# 基本校验：模型至少 1MB，字表是含 chars 的 JSON
sz=$(stat -c%s "$ASSETS/ochwpro.onnx" 2>/dev/null || echo 0)
[ "$sz" -gt 1000000 ] || { echo "下载失败：onnx 太小 ($sz)" >&2; exit 1; }
grep -q '"chars"' "$ASSETS/char_index.json" || { echo "下载失败：字表无 chars" >&2; exit 1; }
echo "[fetch] OK: $(du -h "$ASSETS/ochwpro.onnx" | cut -f1) model + char_index.json"
