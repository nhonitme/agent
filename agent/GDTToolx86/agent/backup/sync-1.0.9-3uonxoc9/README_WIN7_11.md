# AMConnectGDT 1.0.8 — Windows 7 SP1 x86

Dựa trên mã nguồn `D:\AMNOTE\GDTToolpass\GDTToolGit\agent` phiên bản 1.0.8.
Bản này dành cho Windows 7 SP1 / Windows 10 **32-bit**, cũng có thể chạy trên
Windows 64-bit. Giữ API đăng nhập, danh sách, chi tiết, XML và tiến độ của bản gốc.

## Build

Cài **Python 3.8.10 Windows x86**:
https://www.python.org/ftp/python/3.8.10/python-3.8.10.exe

Chạy từ thư mục `agent`:

```bat
build_agent.bat
```

Hoặc gọi trực tiếp `build_agent_win7_11_x86.bat`. Nếu Python nằm ngoài các vị trí
mặc định, đặt `PY38_X86` tới đường dẫn `python.exe` trước khi chạy script.
Script kiểm tra chính xác Python 3.8.10 32-bit, cài thư viện đã khóa phiên bản,
chạy regression tests và đóng gói bằng PyInstaller 5.13.2; sau đó kiểm tra EXE là
PE32 x86. Không dùng Python hoặc virtual environment x64 để build bản này.
Tên thư mục kết quả cũ được giữ để tiện thay thế bản đang dùng:

```text
dist\win7-win11-x86\AMConnectGDT.exe
```

Máy khách chỉ cần EXE và `config.env`, không cần cài Python. Sao chép
`config.env.example` thành `config.env` nếu chưa có cấu hình. Khi nâng cấp,
giữ cấu hình hiện có, thoát agent cũ từ system tray rồi thay EXE.
Script build không ghi đè `config.env`.

Kiểm tra sau khi chạy EXE: mở `http://127.0.0.1:8099/health` (hoặc cổng đã cấu hình).
Kết quả phải có `status=ok`, `version=1.0.8`, `architecture=x86`.

## Điều chỉnh cho Python 3.8 / Windows 7

- Khởi tạo session GDT, hàng đợi kết nối và khóa đăng nhập trong vòng lặp server.
  Tránh lỗi `Future attached to a different loop` khi đăng nhập/tải song song.
- Dùng Windows Selector event loop để hỗ trợ `add_reader` / `add_writer` của
  `curl_cffi` mà không cần thêm luồng selector phụ.
- Giữ `curl_cffi==0.9.0` có wheel win32, xác minh chứng chỉ HTTPS và cấu hình
  Chrome 120 như bản gốc. Giữ Python 3.8.10 và bộ dependency đã khóa.
- `/health` bổ sung phiên bản và kiến trúc để xác nhận đang chạy đúng EXE.

## Chi tiết hóa đơn / HTTP 429

Mặc định 3 worker, 2 lần thử/detail, timeout 25 giây/lần. Khi có 429, các worker
dùng chung cooldown 10 giây và giảm còn 1 request đồng thời; sau 10 detail thành
công liên tiếp sẽ khôi phục số worker. Batch dừng nhận thêm khi có 4 lỗi 429
liên tiếp hoặc 3 detail liên tiếp lỗi kết nối. Giới hạn batch mặc định 3600 giây.
Các giá trị có thể chỉnh trong `config.env`; xem `config.env.example`.

API `/fetch-invoice-details` và `/fetch-all-invoice` trả HTTP **207** cùng
`success=false`, `partial=true` khi có lỗi. AMNote vẫn phải đọc `items` để giữ
các hóa đơn đã tải thành công. Hóa đơn lỗi có `detail=null` và `detail_error_code`:
`DETAIL_FETCH_FAILED`, `GDT_RATE_LIMITED`, `GDT_UNAVAILABLE`, `DETAIL_BATCH_TIMEOUT`.
Có thể gửi lại riêng các hóa đơn lỗi qua `/fetch-invoice-details`.

## Kiểm tra và phạm vi xác nhận

```bat
.venv-win7-x86\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
```

Tests chạy offline: retry/429, dữ liệu partial, thứ tự kết quả, giới hạn worker,
deadline, đăng nhập đồng thời và HTTP nội bộ vượt số connection trong pool.
Không dùng thông tin đăng nhập thật trong tests.

Kết quả kiểm tra ngày 15/10/2026: 11/11 tests đạt trên Python 3.8.10 x86;
EXE 1.0.8 khởi động được trên Windows 10, `/health` trả `architecture=x86`,
system tray và 3 API tiến độ hoạt động, 5 API POST từ chối request thiếu
credentials bằng HTTP 400. Đã kiểm tra cả 36 DLL/PYD trong EXE đều là x86
và không có PE subsystem version cao hơn 6.1.

Mục tiêu triển khai là **Windows 7 SP1 x86**, cần Universal C Runtime và các bản
cập nhật hệ thống cần thiết cho Python 3.8. Máy build hiện tại là Windows 10;
kiểm tra PE32 và smoke test trên máy build chưa thay thế kiểm tra trên Win7 thật/VM.
Cần chạy EXE và thử đăng nhập/tải hóa đơn bằng tài khoản hợp lệ trên máy Win7 đích.

Tham khảo:

- Python trên Windows: https://docs.python.org/3.8/using/windows.html
- PyInstaller và Universal CRT: https://pyinstaller.org/en/v5.13.2/usage.html#windows
- Bản sửa Win7 của curl-impersonate: https://github.com/lexiforest/curl-impersonate/issues/72
