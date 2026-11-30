#!/usr/bin/env bash
set -euo pipefail

# **sender**: set these two paths. Keep config and this script outside SOURCE_DIR.
SOURCE_DIR="/path/to/upload/folder"
CURL_CONFIG="/path/to/curl.conf"

cd -- "$SOURCE_DIR"

find . -type f -print0 | while IFS= read -r -d '' file; do
    relative=${file#./}

    # Escape the local filename for curl's multipart file syntax.
    path=${file//\\/\\\\}
    path=${path//\"/\\\"}

    printf 'Uploading %s ... ' "$relative"
    curl --disable \
        --variable "relative=$relative" \
        --config "$CURL_CONFIG" \
        --form "file=@\"$path\"" \
        --silent \
        --show-error \
        --fail \
        --write-out 'HTTP %{http_code}\n'
done
