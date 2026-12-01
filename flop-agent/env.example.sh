# Copy thành env.sh rồi sửa ADDR. env.sh đã bị .gitignore chặn.
cd "$(dirname "${BASH_SOURCE[0]}")"
export FLOP_PW="$(cat wallet.password)"
export FLOP_INDEXER_URL=https://flop.tensormesh.app
export FLOP_RPC_TIMEOUT_MS=60000        # mạng chậm/proxy: tăng từ 10s mặc định
export NODE_NO_WARNINGS=1
# Chỉ bật khi máy đi qua HTTPS proxy (Claude cloud, công ty...). VPS thường KHÔNG cần.
[ -n "$HTTPS_PROXY$https_proxy" ] && export NODE_USE_ENV_PROXY=1
F="./node_modules/.bin/flop --network testnet --keystore wallet.json --password-env FLOP_PW"
ADDR=5xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
