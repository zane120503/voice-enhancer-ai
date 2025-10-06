# Cài đặt FFmpeg cho Windows

FFmpeg cần thiết để xử lý nhiều format audio như AAC, MP3, M4A, v.v.

## Cách 1: Sử dụng Chocolatey (Khuyến nghị)

1. Mở PowerShell với quyền Administrator
2. Cài đặt Chocolatey (nếu chưa có):
```powershell
Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))
```

3. Cài đặt FFmpeg:
```powershell
choco install ffmpeg
```

## Cách 2: Tải trực tiếp

1. Truy cập https://ffmpeg.org/download.html
2. Tải FFmpeg cho Windows
3. Giải nén vào thư mục (ví dụ: `C:\ffmpeg`)
4. Thêm `C:\ffmpeg\bin` vào PATH environment variable

## Cách 3: Sử dụng winget

```powershell
winget install FFmpeg
```

## Kiểm tra cài đặt

Mở Command Prompt hoặc PowerShell và chạy:
```bash
ffmpeg -version
```

Nếu hiển thị thông tin version thì đã cài đặt thành công.

## Lưu ý

- Sau khi cài đặt, có thể cần restart terminal hoặc IDE
- Nếu vẫn gặp lỗi, thử restart máy tính
- Đảm bảo FFmpeg được thêm vào PATH environment variable
