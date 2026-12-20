#!/bin/zsh
set -eu
cd "${0:A:h}"
export PATH="/opt/homebrew/bin:/usr/local/bin:/Library/Frameworks/Python.framework/Versions/3.13/bin:$PATH"

if [[ ! -x .venv/bin/python ]]; then
    if ! command -v python3.13 >/dev/null; then
        echo "Python 3.13 bulunamadı. https://www.python.org/downloads/macos/ üzerinden kurup tekrar deneyin." >&2
        exit 1
    fi
    python3.13 -m venv .venv
fi
if [[ ! -f .venv/kuruldu || requirements.txt -nt .venv/kuruldu ]]; then
    .venv/bin/python -m pip install -r requirements.txt
    touch .venv/kuruldu
fi

model=yolo11n.onnx
sha256=7d8fd1717d9d5bbab6986cd134afb620649c7a394303d55b1e09fc00804cc5c1
if [[ ! -f "$model" ]]; then
    curl -fL --retry 2 "https://huggingface.co/webnn/yolo11n/resolve/main/onnx/$model" -o "$model.part"
    echo "$sha256  $model.part" | shasum -a 256 -c -
    mv "$model.part" "$model"
fi
echo "$sha256  $model" | shasum -a 256 -c -
exec .venv/bin/python odak.py "$@"
