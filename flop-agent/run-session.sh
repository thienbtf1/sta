#!/usr/bin/env bash
# Chạy ĐÚNG 1 phiên inference nếu số dư đủ. Log: session.log
. "$(dirname "$0")/env.sh"
exec 9>session.lock; flock -n 9 || { echo "Đã có phiên khác đang chạy"; exit 1; }
log(){ echo "[$(TZ=Asia/Ho_Chi_Minh date '+%F %T')] $*" | tee -a session.log; }
bal(){ for t in 1 2 3; do timeout 180 $F --json balance "$ADDR" 2>&1 | sed -n '/^{/,/^}/p' | jq -r '.free // empty' | awk '{ if ($1!="") printf "%.6f\n", $1/1e18 }' | grep . && return; done; }
B=$(bal); log "Số dư trước: $B"
[ -z "$B" ] && { log "Không đọc được số dư"; exit 1; }
MINER=${MINER:-5Hmtfq6pvbGLQnjmrcTuQX87anHmXKsS464Y7vAUBBJmhj9y}
ENDPOINT=${ENDPOINT:-https://edge-01.f.tensormesh.app}
MODEL=${MODEL:-qwen/qwen3-8b}
MAX=$(awk -v b="$B" 'BEGIN{ if (b>=1.03) print 1; else if (b>=0.9) print 0.9; else print 0 }')
[ -n "$MAX_FLOP" ] && [ "$MAX" != "0" ] && MAX=$MAX_FLOP
log "miner=$MINER endpoint=$ENDPOINT model=$MODEL max-flop=$MAX"
[ "$MAX" = "0" ] && { log "Số dư < 0.9 FLOP, bỏ qua"; exit 2; }
OPEN=$(timeout 400 $F channel list --agent "$ADDR" --include-closed --json 2>&1 | sed -n '/^[{[]/,$p')
log "Kênh: $(jq -c '[.. | objects | select(has("status")) | .status] | group_by(.) | map({(.[0]):length}) | add' <<<"$OPEN" 2>/dev/null)"
OUT=$(timeout 2400 $F session run --miner "$MINER" \
  --endpoint "$ENDPOINT" --model "$MODEL" \
  --prompt "Say hello in five words. /no_think" --max-flop "$MAX" --max-tokens 600 \
  --max-duration 1200 --via force --json 2>&1)
echo "$OUT" > session-last.json
J=$(sed -n '/^{/,/^}/p' <<<"$OUT")
log "cooperative=$(jq -r '.. | .cooperative? // empty' <<<"$J" | head -1) verified_turns=$(jq -r '.. | .verified_turns? // empty' <<<"$J" | head -1) settle_tx=$(jq -r '.. | .settle_tx? // empty' <<<"$J" | head -1) channel=$(jq -r '.. | .channel? // empty | tostring' <<<"$J" | head -1)"
log "Số dư sau: $(bal)"
MIN=$(grep -o 'at least [0-9.]* FLOP per turn' <<<"$OUT" | head -1)
[ -n "$MIN" ] && log "MINER TỪ CHỐI: cần escrow $MIN — đừng chạy lại với miner này"
