# Hướng Dẫn Nhanh

## Bước 1: Cài đặt

```bash
# Tạo virtual environment
python -m venv venv

# Kích hoạt (Windows)
venv\Scripts\activate

# Cài đặt packages
pip install -r requirements.txt
```

## Bước 2: Cấu hình

1. Sao chép `env.example` thành `.env`
2. Điền các thông tin API keys:
   - Google Drive API credentials
   - Supabase URL và Key
   - OpenAI API Key
   - Google Sheets ID (nếu cần)

## Bước 3: Chạy Workflow

### Xử lý file cụ thể:
```bash
python main.py <file_id>
```

### Xem ví dụ sử dụng:
```bash
python example_usage.py
```

## Cấu trúc Code

- `src/workflow.py` - Workflow chính
- `src/google_drive.py` - Tích hợp Google Drive
- `src/extractors.py` - Trích xuất file (CSV, PDF, XLSX)
- `src/openai_client.py` - OpenAI (embeddings, summarization)
- `src/supabase_client.py` - Supabase Vector Store
- `src/google_sheets.py` - Google Sheets

## Workflow Flow

1. File mới trong Google Drive
2. Tải file về
3. Kiểm tra dữ liệu đã tồn tại (HTTP API)
4. Trích xuất nội dung (theo loại file)
5. Tổng hợp dữ liệu
6. Tóm tắt (OpenAI)
7. Tạo embeddings và lưu vào Supabase
8. (XLSX) Chuyển đổi và thêm vào Google Sheets

## Troubleshooting

- **Lỗi authentication**: Kiểm tra lại credentials trong `.env`
- **Lỗi file extraction**: Đảm bảo file không bị corrupt
- **Lỗi Supabase**: Kiểm tra table schema và vector extension
- **Lỗi OpenAI**: Kiểm tra API key và credits

Xem `README.md` để biết chi tiết hơn.

