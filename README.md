# RAG Data Processing Workflow

Workflow tự động xử lý tài liệu từ Google Drive, trích xuất nội dung, tóm tắt và lưu trữ vào Supabase Vector Store.

## Tổng quan

Workflow này thực hiện các bước sau:

1. **Google Drive Integration**: Theo dõi và tải file từ Google Drive
2. **HTTP Request**: Kiểm tra xem dữ liệu đã tồn tại chưa
3. **Conditional Logic**: Xử lý logic điều kiện dựa trên kết quả kiểm tra
4. **File Type Switching**: Phân loại và xử lý theo loại file (CSV, PDF, XLSX)
5. **Data Extraction**: Trích xuất nội dung từ các loại file khác nhau
6. **Aggregation**: Tổng hợp dữ liệu đã trích xuất
7. **Summarization**: Tóm tắt nội dung bằng OpenAI
8. **Vector Storage**: Tạo embeddings và lưu trữ vào Supabase Vector Store
9. **Alternative Path (XLSX)**: Xử lý XLSX qua đường dẫn thay thế (chuyển đổi, chỉnh sửa, thêm vào Google Sheets)

## Cấu trúc Project

```
ragdata/
├── src/
│   ├── __init__.py
│   ├── config.py              # Quản lý cấu hình
│   ├── google_drive.py        # Google Drive integration
│   ├── http_client.py         # HTTP client cho API requests
│   ├── extractors.py          # File extractors (CSV, PDF, XLSX)
│   ├── openai_client.py       # OpenAI client (embeddings, summarization)
│   ├── supabase_client.py     # Supabase vector store client
│   ├── google_sheets.py       # Google Sheets integration
│   └── workflow.py            # Workflow orchestrator
├── main.py                    # Entry point
├── workflow.json              # n8n workflow definition
├── config.json                # Workflow configuration
├── requirements.txt           # Python dependencies
├── env.example                # Environment variables template
└── README.md                  # Documentation
```

## Cài đặt

### 1. Clone repository và cài đặt dependencies

```bash
# Tạo virtual environment
python -m venv venv

# Kích hoạt virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Cài đặt dependencies
pip install -r requirements.txt
```

### 2. Cấu hình Environment Variables

Sao chép file `env.example` thành `.env` và điền các thông tin:

```bash
cp env.example .env
```

Chỉnh sửa file `.env` với các thông tin của bạn:

```env
# Google Drive API
GOOGLE_DRIVE_CLIENT_ID=your_google_drive_client_id
GOOGLE_DRIVE_CLIENT_SECRET=your_google_drive_client_secret
GOOGLE_DRIVE_REFRESH_TOKEN=your_refresh_token

# Supabase
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
SUPABASE_TABLE_NAME=documents

# OpenAI
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=text-embedding-3-small
OPENAI_SUMMARY_MODEL=gpt-4-turbo-preview

# HTTP Request Configuration
API_BASE_URL=https://api.example.com
API_CHECK_ENDPOINT=/check-data

# Google Sheets
GOOGLE_SHEETS_ID=your_google_sheets_id
GOOGLE_SHEETS_RANGE=A:Z
```

### 3. Thiết lập Google Drive API

1. Truy cập [Google Cloud Console](https://console.cloud.google.com/)
2. Tạo project mới hoặc chọn project hiện có
3. Bật Google Drive API và Google Sheets API
4. Tạo OAuth 2.0 credentials
5. Lấy Client ID và Client Secret
6. Sử dụng OAuth flow để lấy Refresh Token

### 4. Thiết lập Supabase

1. Tạo account tại [Supabase](https://supabase.com/)
2. Tạo project mới
3. Tạo table với schema:
   ```sql
   CREATE TABLE documents (
     id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
     content TEXT NOT NULL,
     embedding vector(1536),  -- Adjust dimension based on your embedding model
     metadata JSONB,
     created_at TIMESTAMP DEFAULT NOW()
   );
   
   -- Create index for vector similarity search
   CREATE INDEX ON documents USING ivfflat (embedding vector_cosine_ops);
   ```
4. Lấy URL và API Key từ project settings

### 5. Thiết lập OpenAI

1. Tạo account tại [OpenAI](https://platform.openai.com/)
2. Tạo API key
3. Đảm bảo có credits để sử dụng API

## Sử dụng

### Chạy workflow với file ID cụ thể

```bash
python main.py <file_id>
```

Ví dụ:
```bash
python main.py 1a2b3c4d5e6f7g8h9i0j
```

### Chạy workflow và theo dõi file mới

```bash
python main.py
```

Workflow sẽ theo dõi Google Drive để phát hiện file mới (trong production, nên sử dụng webhooks).

### Sử dụng với n8n

1. Import file `workflow.json` vào n8n
2. Cấu hình credentials cho:
   - Google Drive
   - OpenAI
   - Supabase
   - Google Sheets
3. Kích hoạt workflow

## Workflow Steps Chi tiết

### 1. Execute Workflow
- Trigger điểm bắt đầu workflow

### 2. Google Drive - File Created
- Theo dõi sự kiện tạo file mới trong Google Drive

### 3. Google Drive - Download File
- Tải file từ Google Drive về

### 4. HTTP Request
- Gửi request để kiểm tra xem dữ liệu đã tồn tại chưa

### 5. Check Data Existed
- Xử lý response từ HTTP request

### 6. If Exists
- Logic điều kiện: nếu dữ liệu đã tồn tại

### 7. Merge/Combine
- Gộp kết quả từ các nhánh true/false

### 8. Switch (Rules)
- Phân loại file theo MIME type:
  - CSV
  - PDF
  - XLSX

### 9. Extract From File
- Trích xuất nội dung từ file:
  - **CSV**: Đọc dữ liệu dạng bảng
  - **PDF**: Trích xuất text từ các trang
  - **XLSX**: Đọc dữ liệu từ các sheets

### 10. Aggregate
- Tổng hợp tất cả dữ liệu đã trích xuất

### 11. Summarize
- Sử dụng OpenAI để tóm tắt nội dung

### 12. Embed and Store
- Tạo embeddings bằng OpenAI
- Lưu trữ vào Supabase Vector Store

### 13. Alternative Path (XLSX)
- **Convert to XLS**: Chuyển đổi định dạng
- **Edit Fields**: Thêm metadata
- **Append to Sheet**: Thêm vào Google Sheets

## Testing

Tạo file test để kiểm tra các components:

```bash
# Test Google Drive connection
python -c "from src.google_drive import GoogleDriveClient; client = GoogleDriveClient(); print('OK')"

# Test OpenAI connection
python -c "from src.openai_client import OpenAIClient; client = OpenAIClient(); print('OK')"

# Test Supabase connection
python -c "from src.supabase_client import SupabaseVectorStore; store = SupabaseVectorStore(); print('OK')"
```

## Logging

Logs được lưu trong thư mục `logs/` với format:
- `workflow_YYYY-MM-DD.log`
- Rotation hàng ngày
- Giữ logs trong 30 ngày

## Troubleshooting

### Lỗi xác thực Google Drive
- Kiểm tra lại Client ID, Client Secret và Refresh Token
- Đảm bảo đã bật Google Drive API trong Google Cloud Console

### Lỗi Supabase
- Kiểm tra URL và API Key
- Đảm bảo table đã được tạo với đúng schema
- Kiểm tra vector extension đã được cài đặt

### Lỗi OpenAI
- Kiểm tra API Key
- Đảm bảo có credits trong account
- Kiểm tra model name đúng

### Lỗi file extraction
- Đảm bảo file không bị corrupt
- Kiểm tra MIME type được hỗ trợ
- Xem logs để biết chi tiết lỗi

## Development

### Thêm extractor mới

1. Tạo class mới kế thừa `BaseExtractor` trong `src/extractors.py`
2. Implement method `extract()`
3. Thêm vào `ExtractorFactory._extractors`

### Thêm bước xử lý mới

1. Thêm logic vào `WorkflowOrchestrator.execute_workflow()` trong `src/workflow.py`
2. Cập nhật `workflow.json` nếu sử dụng n8n

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

