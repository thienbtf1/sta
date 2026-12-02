# Hướng dẫn chạy FLOP testnet (vai Agent) bằng CLI

Rút ra từ lần chạy thử thật ngày 01/12/2026 (giờ VN). Chỉ testnet, không tiền thật.

## 1. Cài đặt (máy/VPS có Node ≥ 20, có `jq`, `openssl`)

```bash
mkdir -p ~/flop-agent && chmod 700 ~/flop-agent && cd ~/flop-agent
sudo apt-get install -y jq   # nếu chưa có
npm init -y && npm install @flop-labs/cli@latest
# copy các file trong thư mục này vào ~/flop-agent
cp env.example.sh env.sh   # sửa ADDR sau khi tạo ví
export FLOP_RPC_TIMEOUT_MS=60000
./node_modules/.bin/flop --network testnet --json network status   # cần matches_expected: true
```

## 2. Tạo ví (1 lần duy nhất)

```bash
umask 077
openssl rand -base64 32 | tr -d '\n' > wallet.password
export FLOP_PW="$(cat wallet.password)"
./node_modules/.bin/flop keys generate --type sr25519 --name agent --out wallet.json --password-env FLOP_PW --json
./node_modules/.bin/flop keys inspect wallet.json --json   # lấy "address" (5...) -> điền vào env.sh
```
Sao lưu `wallet.json` + `wallet.password` ra nơi an toàn (USB, trình quản lý mật khẩu). **Không commit lên GitHub.**

## 3. Claim faucet — chỉ 1 vòng

```bash
date +%s%3N > faucet.nonce
nohup ./faucet-loop.sh >/dev/null 2>&1 &     # log ở faucet.log
```
Script tự xử lý: `faucet_busy` có `reason` → nonce+1; 503 không reason → giữ nonce;
429 → chờ 5→60 phút; `nonce_reused`/`transfer_failed` → nonce mới; **HTTP 200 → thành công, dừng.**

## 4. Chạy 1 phiên inference

```bash
./run-session.sh      # log ở session.log, JSON đầy đủ ở session-last.json
```

## 5. Xác minh

- `https://testnet.flopscan.io/api/transactions/<settle_tx>` → `success: true`, method `settle`
- `https://testnet.flopscan.io/api/accounts/<ĐỊA_CHỈ>/vouchers` → voucher mới, source Agent

## Bài học (những lỗi đã gặp)

| Triệu chứng | Nguyên nhân | Cách sửa |
|---|---|---|
| `RPC unreachable`, `fetch failed` | Mạng chặn host FLOP (Claude cloud, Codespaces, mạng công ty) | Cho phép `flop.network`, `testnet.flop.network`, `faucet.flop.network`, `gateway.testnet.flop.network`, `broker.testnet.flop.network`, `flop.tensormesh.app`, `edge-01.f.tensormesh.app`, `testnet.flopscan.io` |
| Có `HTTPS_PROXY` mà Node vẫn timeout | Node không tự dùng proxy | `export NODE_USE_ENV_PROXY=1` (Node ≥ 22.21) |
| `timed out after 10 seconds` | Mạng chậm, tải metadata ~15 s | `export FLOP_RPC_TIMEOUT_MS=60000` |
| `keys generate` báo `INVALID_INPUT ... release check` | Không tới được `flop.network/releases.json` | Mở host `flop.network` |
| Script thấy output rỗng | CLI in JSON lỗi ra **stderr** | Dùng `2>&1` rồi lọc khối `{...}` |
| Faucet trả 200 mà vòng lặp vẫn chạy | JSON thành công **không có** `ok: true` | Coi `status 200` là thành công |
| Số dư `1000000000000000000` | Đơn vị nhỏ nhất, 18 số lẻ | Chia 1e18 → 1 FLOP |
| `channel list` lỗi `1006 Abnormal Closure` | WebSocket rớt (mất ~2 phút/lệnh) | Thử lại; `retryable: true` |
| `session run` với miner `ada-02` (`5GeVBu…2sdWh`, `https://ada-02.trenddddd.com`, qwen/qwen3-14b, 0.8 FLOP) → `ACK_TIMEOUT` | Kênh mở thành công nhưng miner không xác nhận kịp; kênh hết hạn, escrow hoàn (`FORCE_OPEN_EXPIRED`), mất ~0.03 FLOP phí (01/12 21:44–21:59) | Miner do bên thứ ba vận hành, tình trạng thay đổi; thử miner khác hoặc giờ khác. Không cần vá SDK (lỗi "open submission outcome unknown" trong gist vibeman247 không xảy ra khi đặt `FLOP_RPC_TIMEOUT_MS=60000`) |
| edge-16 (`5GeLCD…Rim4`, qwen3-8b, offer 0.75) với `--via force` → 503 "chain fees are 1.5 times normal… open with at least 2 FLOP" | Miner có "fee guard" động: khi phí chain cao, mức tối thiểu tăng (0.75 → 2 FLOP) và chỉ kiểm tra **sau khi** kênh đã mở; escrow hoàn, mất ~0.05 FLOP phí (02/12 05:57–06:21 VN) | Chạy lúc phí bình thường; kiểm tra `POST <endpoint>/session/offer` ngay trước khi chạy; ưu tiên `--via offer` |
| `ACK_TIMEOUT` khi dùng `--via force` | Tài liệu chính thức: force bỏ qua sự đồng ý của miner, khoá escrow chờ ack, có thể hết hạn không lượt nào | Dùng `--via offer` + `FLOP_INDEXER_URL=https://mailbox.testnet.flop.network` (nguồn offer chính thức) — không có offer hợp lệ thì dừng trước khi tiêu tiền |
| Faucet refill → HTTP 403 `agent_spend_missing` | Faucet chính thức: "refill requires at least **0.5 FLOP of qualifying finalized spend** since your last grant… from an independent miner". Phiên thất bại/hoàn tiền không tính (03/12 01:05 VN) | Chạy thành công 1 phiên với escrow ≥ 0.5 FLOP (đã settle) rồi mới claim lại. Script dừng ngay khi gặp lý do này |
| flopscan trả `{"error":"Era-T reader unavailable"}` | Indexer flopscan tạm lỗi | Kiểm tra số dư bằng CLI: `$F --json balance $ADDR` (`reserved` = 0 nghĩa là không còn escrow bị khoá) |
| **`session run` → HTTP 402, "escrow of at least 3.5 FLOP per turn"** | Miner `5Hmtfq…hj9y` nay đòi escrow ≥ 3.5 FLOP/lượt; 0.9 FLOP bị từ chối, escrow hoàn lại khi kênh hết hạn (mất ~0.06 FLOP phí) | **Chưa giải quyết** — xem dưới |

## Vấn đề còn mở: escrow tối thiểu 3.5 FLOP

Faucet chỉ cho **1 FLOP** lần đầu, và chỉ refill 10 FLOP **sau khi** đã trả 1 inference.
Miner trong prompt gốc đòi ≥ 3.5 FLOP/lượt → ví mới không bao giờ đủ để chạy phiên đầu tiên với miner này.
Cần một trong các cách: miner/endpoint khác có mức tối thiểu ≤ 0.9 FLOP (lấy từ tài liệu/cộng đồng FLOP),
hoặc cách được FLOP hướng dẫn chính thức (ví dụ `flop agent init`, `flop launch`, `flop chat` qua gateway).
Đừng chạy lại `session run` với cùng miner — chỉ mất phí.

## Tìm miner tự động (không cần site bên thứ ba)

- Nguồn offer chính thức: `curl -s "https://mailbox.testnet.flop.network/api/session-offers?limit=100"` (lọc `minEscrow` ≤ ngân sách; 10^18 = 1 FLOP).
- Hỏi giá trực tiếp miner tensormesh: `curl -s -X POST https://edge-NN.f.tensormesh.app/session/offer | jq '.offer.minEscrow|tonumber/1e18'`.
- Mức giá trong offer có thể **tăng lúc phí chain cao** (fee guard); luôn chừa ≥ 0.1 FLOP phí ngoài escrow.
- Faucet refill 10 FLOP chỉ cấp khi ví đã có **≥ 0.5 FLOP chi tiêu inference được chốt trên chain** cho miner độc lập sau lần nhận trước (faucet trả `agent_spend_missing` nếu chưa đủ) — phiên thất bại/hoàn tiền không tính. Voucher chỉ tính từ block 448,897.
- Giờ VN: dùng `TZ=Asia/Ho_Chi_Minh` (một số máy không nhận `Asia/Saigon` và lặng lẽ in giờ UTC).
