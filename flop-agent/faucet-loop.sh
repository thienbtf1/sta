#!/usr/bin/env bash
# Vòng claim faucet DUY NHẤT, theo quy tắc nonce. Log: faucet.log
. "$(dirname "$0")/env.sh"
exec 9>faucet.lock; flock -n 9 || { echo "Đã có vòng khác đang chạy"; exit 1; }
log(){ echo "[$(TZ=Asia/Ho_Chi_Minh date '+%F %T')] $*" | tee -a faucet.log; }
backoff429=300
while :; do
  N=$(cat faucet.nonce)
  RAW=$($F faucet request --nonce "$N" --json 2>&1); OUT=$(sed -n '/^{/,/^}/p' <<<"$RAW")
  OK=$(jq -r '.ok // false' <<<"$OUT" 2>/dev/null); ST=$(jq -r '.status // empty' <<<"$OUT" 2>/dev/null)
  RS=$(jq -r '.reason // empty' <<<"$OUT" 2>/dev/null); RA=$(jq -r '.retry_after_seconds // 0' <<<"$OUT" 2>/dev/null)
  [ "$ST" != "503" ] && echo "$OUT" >> faucet.log
  if [ "$OK" = "true" ] || [ "$ST" = "200" ]; then log "THÀNH CÔNG nonce=$N — nonce này đã được trả, lượt refill sau phải dùng nonce mới"; date +%s%3N > faucet.nonce; exit 0; fi
  log "nonce=$N status=$ST reason=${RS:-<none>} retry_after=$RA"
  [ -z "$ST$RS" ] && log "Lỗi khác: $(echo "$RAW" | head -c 300 | tr '\n' ' ')"
  sleep_s=70
  if [ "$ST" = "429" ]; then sleep_s=$(( RA>backoff429 ? RA : backoff429 )); backoff429=$(( backoff429*2>3600 ? 3600 : backoff429*2 ))
  else
    case "$RS" in
      nonce_reused|transfer_failed|transfer_preparation_failed) date +%s%3N > faucet.nonce; log "-> nonce mới $(cat faucet.nonce)";;
      faucet_busy) echo $((N+1)) > faucet.nonce; log "-> nonce+1 = $((N+1))";;
      signing_held|indexer_unavailable) sleep_s=$(( RA>70 ? RA : 70 ));;
      "") : ;;  # 503 không reason: giữ nonce
      *) log "DỪNG: faucet từ chối (reason=$RS) — giữ nonce, không thử lại tự động"; echo "$OUT" >> faucet.log; exit 4;;
    esac
  fi
  log "chờ ${sleep_s}s"; sleep "$sleep_s"
done
