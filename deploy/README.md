# Host Chalkline trên Oracle Cloud Always Free

Một máy ảo miễn phí chạy tất cả: app (FastAPI + DuckDB), PostgreSQL chấm bài (chỉ qua Unix
socket, không mở cổng), Caddy lo HTTPS. Đã thử với 50 người bấm Run cùng lúc (2026-11-12):
không lỗi, chậm nhất ~4 giây, RAM app < 1 GB.

```
Trình duyệt ──HTTPS──> Caddy :443 ──> uvicorn 127.0.0.1:8000 (1 worker) ──socket──> PostgreSQL
```

## 1. Tạo máy ảo (làm một lần, trên web Oracle)

1. Đăng ký <https://www.oracle.com/cloud/free/> (cần thẻ để xác minh, không bị trừ tiền).
   Chọn *Home region* gần Việt Nam (Singapore, Tokyo…). Không đổi được về sau.
2. **Compute → Instances → Create instance**
   - Image: **Canonical Ubuntu 24.04**
   - Shape: **Ampere (VM.Standard.A1.Flex)**, 2 OCPU / 12 GB là dư (free tới 4 OCPU / 24 GB).
     Báo "Out of capacity" thì thử lại sau, hoặc đổi Availability Domain.
   - Networking: để mặc định, có *public IPv4*.
   - SSH keys: **Save private key**, lưu vào WSL, ví dụ `~/.ssh/oracle.key`, rồi `chmod 600 ~/.ssh/oracle.key`.
3. Mở cổng web: vào instance → **Subnet** → **Security List** mặc định → **Add Ingress Rules**,
   thêm 2 rule: Source `0.0.0.0/0`, TCP, Destination port `80`, và một rule y vậy cho `443`.
4. Tên miền của server: dùng `<ip-gạch-ngang>.sslip.io`, tự trỏ về IP, không cần đăng ký
   (máy hiện tại: `168-110-38-21.sslip.io`). Người dùng vào qua Vercel (mục bên dưới), nên
   tên này chỉ là địa chỉ gốc của server.

### Tạo máy bằng script (khi web báo "Out of capacity")

`deploy/oracle-create-vm.sh` tự thử lại mỗi ~90 giây cho tới khi Oracle có chỗ, thử cả
2 OCPU/12 GB lẫn 1 OCPU/6 GB (sau này tăng lên được bằng Edit shape). Lần đầu nó cũng tạo
mạng riêng (`chalkline-vcn`) đã mở sẵn cổng 22/80/443 và gán IP public, nên **bỏ qua bước 1.3**.

1. Cài OCI CLI trên WSL: `uv tool install --python 3.12 oci-cli` rồi `oci --version`
   (đã cài sẵn trên máy này, bản 3.96.2).
2. Tạo API key: góc phải trên Oracle Console → **My profile** → **API keys** → **Add API key**
   → *Generate API key pair* → **Download private key** → **Add**.
3. Lưu private key: `mkdir -p ~/.oci && mv ~/Downloads/*.pem ~/.oci/oci_api_key.pem && chmod 600 ~/.oci/oci_api_key.pem`
   (file tải về trên Windows nằm ở `/mnt/c/Users/<tên>/Downloads/`).
4. Oracle hiện *Configuration file preview*: copy toàn bộ vào `~/.oci/config`, sửa dòng
   `key_file=~/.oci/oci_api_key.pem`, rồi `chmod 600 ~/.oci/config`.
5. Thử đăng nhập: `oci iam region-subscription list` (ra tên region là được).
6. Chạy, để WSL mở:
   ```bash
   nohup deploy/oracle-create-vm.sh > ~/oracle-vm.log 2>&1 &
   tail -f ~/oracle-vm.log        # Ctrl+C chỉ dừng xem log, script vẫn chạy
   ```
   Có thể mất vài giờ. Tạo được thì log in ra IP và đoạn `~/.ssh/config` (key SSH ở
   `~/.ssh/oracle_chalkline`). Dừng hẳn: `pkill -f oracle-create-vm`.

Script không bao giờ tạo máy thứ hai: đã có máy tên `chalkline` thì nó chỉ in IP rồi dừng.

## 2. Kết nối SSH từ WSL

Thêm vào `~/.ssh/config`:

```
Host chalkline
  HostName <public-ip>
  User ubuntu
  IdentityFile ~/.ssh/oracle.key
```

Thử: `ssh chalkline` (lần đầu gõ `yes`). WSL cần rsync: `sudo apt install rsync`.

## 3. Đưa code lên và cài đặt

Trên WSL, trong thư mục `app/`:

```bash
deploy/push.sh chalkline                                   # build frontend + upload
ssh chalkline 'bash ~/chalkline/deploy/setup-server.sh 168-110-38-21.sslip.io'
```

`setup-server.sh` in ra mật khẩu đăng nhập (`admin / ...`), lưu nó lại. Mật khẩu nằm trong
`~/chalkline/.env` trên server; sửa ở đó rồi `sudo systemctl restart chalkline` để đổi.

Mở `https://168-110-38-21.sslip.io`. Lần đầu Caddy xin chứng chỉ HTTPS mất khoảng nửa phút.
Chạy lại `setup-server.sh` thì truyền **mọi** tên server cần trả lời: tên không có trong lệnh
sẽ ngừng chạy.

## 4. Cập nhật về sau

```bash
deploy/push.sh chalkline
```

Build, upload phần đã đổi, cập nhật thư viện Python, restart app (mất vài giây). Ai đang làm
bài sẽ mất bảng tự thêm trong Sandbox (Sandbox lưu trong RAM); không ai bị đăng xuất, và
tiến độ học không mất (lưu trong trình duyệt, và trên server với tài khoản Google). Nên cập nhật ngoài giờ học.

Nội dung bài học thay đổi → chỉ cần `push.sh`. Dữ liệu PostgreSQL (`datasets/sales_orders_v1`)
thay đổi → hỏi lại trước khi làm, cluster trên server không tự migrate.

## Tên miền chalklinedata.vercel.app (Vercel, miễn phí)

Từ 2026-11-13, Vercel (gói Hobby) phục vụ phần giao diện tại **https://chalklinedata.vercel.app**.
Mọi request `/api/*` được Vercel chuyển tiếp về server Oracle (`deploy/vercel/vercel.json`),
nên đăng nhập, Sandbox riêng của từng trình duyệt và chấm bài PostgreSQL vẫn ở server, và
trình duyệt chỉ thấy một địa chỉ (cookie hoạt động bình thường). Đích chuyển tiếp là
`https://168-110-38-21.sslip.io` (DuckDNS đã gỡ ngày 2026-11-13).

- `deploy/push.sh` tự cập nhật luôn Vercel sau khi cập nhật server (khi máy đã liên kết
  project, tức có `deploy/.vercel-site/chalklinedata/.vercel/project.json`).
- Chỉ cập nhật Vercel: `deploy/push-vercel.sh` (sau khi đã build `frontend/dist`).
- Máy mới: `npx vercel login`, rồi chạy `deploy/push-vercel.sh` một lần; tên thư mục
  `chalklinedata` chính là tên project trên Vercel.
- Nếu đổi tên miền của server Oracle, sửa `destination` trong `deploy/vercel/vercel.json`.

## Đăng nhập bằng Google (spec 059)

Màn hình đăng nhập hiện **Continue with Google** khi server có đủ 3 biến trong
`~/chalkline/.env`. Tài khoản chung (`STEPWISE_USER`) vẫn dùng được. Phiên đăng nhập, tài
khoản Google và tiến độ học của từng người lưu trong `~/chalkline/.local/accounts.sqlite3`
trên server (`push.sh` không đụng tới), nên deploy hay restart không ai bị đăng xuất.

Tạo OAuth client (làm một lần, miễn phí):

1. Mở <https://console.cloud.google.com/>, tạo project mới, ví dụ `chalkline`.
2. **APIs & Services → OAuth consent screen** (hoặc **Google Auth Platform → Branding**):
   - User type: **External**. App name `Chalkline`, điền email hỗ trợ và email liên hệ.
   - **Audience**: bấm **Publish app** (đưa sang *In production*). Nếu để *Testing* thì chỉ
     những email có trong danh sách *Test users* đăng nhập được. App chỉ xin
     `openid email profile`, nên không phải chờ Google duyệt.
3. **Credentials → Create credentials → OAuth client ID**:
   - Application type: **Web application**.
   - Authorized JavaScript origins: `https://chalklinedata.vercel.app`
   - Authorized redirect URIs: `https://chalklinedata.vercel.app/api/auth/google/callback`
   - **Create**, rồi copy *Client ID* và *Client secret*.
4. Thêm vào `.env` trên server, rồi restart:
   ```bash
   ssh chalkline
   nano ~/chalkline/.env
   #   CHALKLINE_PUBLIC_URL=https://chalklinedata.vercel.app
   #   CHALKLINE_GOOGLE_CLIENT_ID=....apps.googleusercontent.com
   #   CHALKLINE_GOOGLE_CLIENT_SECRET=....
   sudo systemctl restart chalkline
   ```
5. Thử: `curl -s https://chalklinedata.vercel.app/api/auth/providers` phải ra `"google":true`.

Đổi tên miền thì sửa `CHALKLINE_PUBLIC_URL` và redirect URI trong Google cho khớp.
Sao lưu tài khoản: `scp chalkline:chalkline/.local/accounts.sqlite3 ~/`.

## Không bao giờ lên server

`push.sh` loại ra: `.env` (mật khẩu), `.local/` (cluster Postgres ở máy, file crawl thô
`datalemur.json`), `.git`, `node_modules`, `.venv`. **Không** bật `CHALKLINE_ENABLE_DRAFT_GRADING`
trên server. `private/` (đáp án) có lên server vì backend chấm bài cần nó, nhưng không bao
giờ được trả về trình duyệt.

Ngoại lệ (từ 2026-11-13, theo quyết định của chủ dự án): `push.sh` upload đúng 2 file bài
interview ngoài git, `.local/interview-sources/cases.json` (54 bài DataLemur) và `practice.json` (122 bài sql-practice), và server
đặt `CHALKLINE_LOCAL_INTERVIEWS=1`. Tổng cộng 192 bài. Đặt `0` rồi restart thì chỉ còn 16 bài
gốc của app.

## Khi có sự cố

| Việc | Lệnh (trên server) |
|---|---|
| Xem log app | `journalctl -u chalkline -f` |
| Restart app | `sudo systemctl restart chalkline` |
| Trạng thái | `systemctl status chalkline chalkline-postgres caddy` |
| Log HTTPS | `journalctl -u caddy -n 50` |
| Postgres còn chạy? | `CHALKLINE_PG_BIN=$(ls -d /usr/lib/postgresql/*/bin \| tail -1) ~/chalkline/datasets/sales_orders_v1/manage.sh status` |

- Web không mở được từ ngoài nhưng `curl -I http://127.0.0.1:8000` trên server ra 200: thiếu
  Ingress rule 80/443 (bước 1.3), hoặc DuckDNS chưa trỏ đúng IP.
- Oracle có thể thu hồi máy Always Free bị coi là "bỏ không" (CPU rất thấp nhiều ngày). Nâng
  tài khoản lên *Pay As You Go* (vẫn 0đ nếu chỉ dùng tài nguyên free) thì không bị thu hồi.

## Giới hạn hiện tại

- Ngoài Google, chỉ có một tài khoản chung (`STEPWISE_USER` / `STEPWISE_PASSWORD`); tài
  khoản chung không lưu tiến độ lên server (nhiều người dùng chung).
- Chạy đúng **1 worker**: Sandbox của từng trình duyệt nằm trong RAM của tiến trình (phiên
  đăng nhập thì đã lưu ở SQLite). Đừng thêm `--workers`.
- Mỗi trình duyệt một Sandbox riêng (tối đa 200, tự đóng sau 30 phút không dùng); chấm bài
  PostgreSQL 4 lượt song song, Interview 4 lượt, quá thì xếp hàng tối đa 5 giây.
