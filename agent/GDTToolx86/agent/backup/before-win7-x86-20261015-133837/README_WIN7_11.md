# Build AMConnectGDT cho Windows 7, 10 và 11

Bản tương thích dùng Python 3.8.10, PyInstaller 5.13.2 và `curl_cffi` (TLS/JA3
giống Chrome — tránh GDT WAF 403). Không build bằng Python 3.9+ vì đã bỏ hỗ trợ
Windows 7.

Cần hai executable riêng: **x64** và **x86**. Máy 32-bit không chạy được bản
x64.

## Build x64 (Windows 7 / 10 / 11 64-bit)

Yêu cầu: Python 3.8.10 x64.

```bat
build_agent_win7_11.bat
```

Kết quả:

```text
dist\win7-win11-x64\AMConnectGDT.exe
```

## Build x86 (Windows 7 / 10 32-bit)

Yêu cầu: Python 3.8.10 **Windows x86** (32-bit), không dùng bản amd64.

Tải installer:

```text
https://www.python.org/ftp/python/3.8.10/python-3.8.10.exe
```

Đường dẫn thường gặp sau khi cài:

```text
%LOCALAPPDATA%\Programs\Python\Python38-32\python.exe
```

Chạy:

```bat
build_agent_win7_11_x86.bat
```

Kết quả:

```text
dist\win7-win11-x86\AMConnectGDT.exe
```

## Thư mục phát hành

Mỗi bản (x64 hoặc x86) cần có:

```text
AMConnectGDT.exe
config.env
```

Sao chép `config.env.example` thành `config.env` trước khi chạy.

## Phạm vi tương thích

| Bản | Hệ điều hành |
|-----|----------------|
| `win7-win11-x64` | Windows 7 SP1 / 10 / 11 **64-bit** |
| `win7-win11-x86` | Windows 7 SP1 / 10 **32-bit** |

Windows 7 nên được cài đầy đủ bản cập nhật hệ thống, Universal C Runtime, chứng
chỉ gốc và TLS 1.2 để kết nối HTTPS tới GDT.
