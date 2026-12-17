# AMConnectGDT 1.1.0 — Windows 7 SP1 x86

Đồng bộ logic từ mã nguồn `D:\AMNOTE\pythonEKv2\pythonEKv2` phiên bản 1.1.0.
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
Kết quả phải có `status=ok`, `version=1.1.0`, `architecture=x86`.

## Tra cứu máy tính tiền (v1.0.10)

- MTT mua vào và bán ra lấy CAPTCHA riêng cho từng yêu cầu danh sách, bao gồm phân trang và thử lại.
- CAPTCHA chỉ được dùng khi có key, đọc đúng 6 ký tự và không có ký tự chưa nhận diện. Mã không đạt được bỏ để lấy mới, tối đa 10 lần mỗi lượt; hết lượt không gửi mã lỗi lên GDT.
- Khoảng tìm kiếm MTT tự chia thành từng đoạn tối đa 10 ngày lịch; kết quả được gộp và loại trùng.
- Tạm tắt timeout HTTP cho danh sách MTT để chờ GDT trả phản hồi; các API khác giữ cấu hình hiện tại.

## Giãn request GDT (v1.0.10)

- Mọi request gửi GDT bắt đầu cách nhau ít nhất 5 giây, dùng chung cho toàn agent, kể cả nhiều tài khoản hoặc worker.
- Áp dụng CAPTCHA, đăng nhập, danh sách, chi tiết, XML và các lần thử lại. Request đầu tiên được gửi ngay.
- Thời gian chờ lượt không tính vào timeout HTTP chi tiết; giới hạn tổng thời gian batch vẫn áp dụng.

## Sửa lỗi khóa và log debug (v1.0.10)

- Khóa token và khóa giãn request được khởi tạo trong vòng lặp server; sửa lỗi Python 3.8 `Future attached to a different loop` khi nhiều worker tải chi tiết.
- Mặc định `AGENT_LOG_LEVEL=DEBUG`: ghi URL (che `ckey`, `cvalue`), mã HTTP, thời gian phản hồi, thông báo lỗi GDT và vị trí phát sinh ngoại lệ chi tiết. Không ghi token hoặc mật khẩu trong các log debug này.
- Log khởi động ghi phiên bản và dấu hiệu `async-lock fix` để nhận biết đúng bản EXE, kể cả khi giữ cùng số phiên bản 1.0.10.

## Thông báo nguồn bị bỏ qua cho client (v1.0.9)

- `/fetch-invoice-list` và `/fetch-all-invoice` trả thêm `skipped_sources`: mỗi phần tử có `source`, `source_name`, `type_search`, `reason_code`, `message` và `page` nếu lỗi phản hồi tại một trang. Mảng rỗng nếu không bỏ qua nguồn nào.
- Trường `message` của phản hồi tổng hợp thông báo để client hiển thị, bao gồm: “Nếu quý khách hàng không xuất loại hóa đơn này thì có thể bỏ qua”. Cảnh báo áp dụng cả nguồn bị bỏ qua do ngoại lệ khác hoặc dừng giữa chừng khi GDT trả lỗi; các trang đã lấy thành công trong trường hợp sau vẫn được giữ lại.
- Giữ nguyên quy tắc HTTP/`success` hiện tại: bỏ qua nguồn không tự đổi kết quả thành lỗi; client cần đọc `skipped_sources` để biết danh sách chưa đầy đủ. Lỗi chi tiết vẫn trả HTTP 207 như trước.

## Bỏ qua nguồn máy tính tiền lỗi kết nối (v1.0.9)

- Timeout HTTP mặc định là 10 giây. API danh sách vẫn thử tối đa 3 lần cho mỗi trang; đây không phải giới hạn tổng thời gian quét một nguồn.
- Khi nguồn máy tính tiền (`sco-query`) gặp `_GDTTransportError` sau 3 lần thử một trang, agent ghi log và bỏ qua nguồn đó để tiếp tục tiến trình.
- Áp dụng cho `/fetch-invoice-list` và bước lấy danh sách của `/fetch-all-invoice`; giữ kết quả các nguồn khác đã lấy thành công.
- Tổng hóa đơn trả về không bao gồm nguồn máy tính tiền bị bỏ qua. Nguồn thông thường (`query`) vẫn báo lỗi khi hết số lần thử kết nối.

## Điều chỉnh cho Python 3.8 / Windows 7

- Khởi tạo session GDT, hàng đợi kết nối và khóa đăng nhập trong vòng lặp server.
  Tránh lỗi `Future attached to a different loop` khi đăng nhập/tải song song.
- Dùng Windows Selector event loop để hỗ trợ `add_reader` / `add_writer` của
  `curl_cffi` mà không cần thêm luồng selector phụ.
- Giữ `curl_cffi==0.9.0` có wheel win32, xác minh chứng chỉ HTTPS và cấu hình
  Chrome 120 như bản gốc. Giữ Python 3.8.10 và bộ dependency đã khóa.
- `/health` bổ sung phiên bản và kiến trúc để xác nhận đang chạy đúng EXE.

## Chi tiết hóa đơn / HTTP 429

Mặc định 3 worker, 2 lần thử/detail; `DETAIL_REQUEST_TIMEOUT=0` tắt timeout từng request detail.
Nếu `config.env` có giá trị cũ 8 hoặc 25, đổi về 0 để dùng hành vi mới. Khi có 429, các worker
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

Kết quả đồng bộ source 1.1.0 ngày 27/10/2026: 32/32 tests đạt trên Python
3.8.10 x86, gồm HTTP nội bộ với số request vượt connection pool và kiểm tra
khóa/session thuộc vòng lặp server. Chưa build lại EXE cho lần đồng bộ này.

```bat
.venv-win7-x86\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
```

Tests chạy offline: retry/429, dữ liệu partial, thứ tự kết quả, giới hạn worker,
deadline, đăng nhập đồng thời và HTTP nội bộ vượt số connection trong pool.
Không dùng thông tin đăng nhập thật trong tests.

Kết quả kiểm tra bản 1.0.9 ngày 23/10/2026: 19/19 tests đạt trên Python 3.8.10
x86. EXE là PE32 x86, khởi động được trên máy build; `/health` trả
`version=1.0.9`, `architecture=x86`. Ba API tiến độ hoạt động và năm API POST
từ chối request thiếu credentials bằng HTTP 400.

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
