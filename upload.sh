#!/usr/bin/env bash
set -euo pipefail

# Set these two paths. Keep the config and this script outside SOURCE_DIR.
SOURCE_DIR="/path/to/upload/folder"
CURL_CONFIG="/path/to/curl.conf"

# Extract the destination prefix and keep the remaining signed fields.
prefix=''
config=()
key_pattern='^form-string = "key=([^"\\]*)\$\{filename\}"$'
while IFS= read -r line || [[ -n $line ]]; do
    if [[ $line =~ $key_pattern ]]; then
        prefix=${BASH_REMATCH[1]}
    else
        config+=("$line")
    fi
done < "$CURL_CONFIG"
: "${prefix:?Could not find the destination prefix in the curl config}"

cd -- "$SOURCE_DIR"

find . -type f -print0 | while IFS= read -r -d '' file; do
    [[ -f $file && ! -L $file ]] || continue
    relative=${file#./}

    # Escape the local path for curl's multipart form syntax.
    path=${file//\\/\\\\}
    path=${path//\"/\\\"}

    printf 'Uploading %s ... ' "$relative"
    curl --disable --config <(printf '%s\n' "${config[@]}") \
        --form-string "key=$prefix$relative" \
        --form "file=@\"$path\"" \
        --silent \
        --show-error \
        --fail \
        --write-out 'HTTP %{http_code}\n'
done
