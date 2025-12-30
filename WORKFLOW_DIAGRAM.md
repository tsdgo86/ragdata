# Workflow Diagram

Mô tả chi tiết workflow xử lý tài liệu:

```
┌─────────────────┐
│ Execute Workflow│
└────────┬────────┘
         │
         ▼
┌──────────────────────┐
│ Google Drive         │
│ fileCreated          │
└────────┬─────────────┘
         │ Success
         ▼
┌──────────────────────┐
│ Google Drive         │
│ download: file       │
└────────┬─────────────┘
         │ Success
         ▼
┌──────────────────────┐
│ HTTP Request         │
│ (Check data exists)  │
└────────┬─────────────┘
         │ Success
         ▼
┌──────────────────────┐
│ ChekDataExited       │
│ (Process response)   │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ if exits             │
│ (Conditional)        │
└───┬──────────────┬───┘
    │ true         │ false
    │              │
    └──────┬───────┘
           │
           ▼
    ┌──────────────┐
    │ combine      │
    │ (Merge)      │
    └──────┬───────┘
           │
           ▼
    ┌──────────────┐
    │ mode: Rules  │
    │ (Switch)     │
    └──┬─────┬─────┬──┘
       │     │     │
    CSV│  PDF│  XLSX│
       │     │     │
       ▼     ▼     ▼
    ┌────┐ ┌────┐ ┌──────────┐
    │CSV │ │PDF │ │XLSX      │
    │Ext │ │Ext │ │Extract   │
    └─┬──┘ └─┬──┘ └─┬────┬───┘
      │      │      │    │
      │      │      │    │ (Alternative path)
      │      │      │    │
      └──┬───┴──┬───┘    │
         │      │        │
         ▼      ▼        ▼
      ┌─────────────┐  ┌──────────────┐
      │ Aggregate   │  │ Convert to   │
      │             │  │ XLS          │
      └──────┬──────┘  └──────┬───────┘
             │                │
             ▼                ▼
      ┌─────────────┐  ┌──────────────┐
      │ Summarize   │  │ manual       │
      │ (OpenAI)    │  │ (Edit Fields)│
      └──────┬──────┘  └──────┬───────┘
             │                │
             ▼                ▼
      ┌──────────────────────────┐
      │ EmbeddDocument           │
      │ (Supabase Vector Store)  │
      │                          │
      │ Inputs:                  │
      │ - Embeddings (OpenAI)    │
      │ - Document               │
      └──────────────────────────┘
                                 │
                                 ▼
                          ┌──────────────┐
                          │ append: sheet│
                          │ (Google Sheets)│
                          └──────────────┘
```

## Workflow Steps

### Main Path

1. **Execute Workflow** → Trigger điểm bắt đầu
2. **Google Drive - fileCreated** → Phát hiện file mới
3. **Google Drive - download: file** → Tải file về
4. **HTTP Request** → Kiểm tra dữ liệu đã tồn tại
5. **ChekDataExited** → Xử lý response
6. **if exits** → Logic điều kiện
7. **combine** → Gộp kết quả
8. **mode: Rules (Switch)** → Phân loại file type
9. **Extract From File** → Trích xuất nội dung:
   - CSV Extractor
   - PDF Extractor
   - XLSX Extractor
10. **Aggregate** → Tổng hợp dữ liệu
11. **Summarize** → Tóm tắt bằng OpenAI
12. **EmbeddDocument** → Tạo embeddings và lưu vào Supabase

### Alternative Path (XLSX)

1. **Convert to XLS** → Chuyển đổi định dạng
2. **manual (Edit Fields)** → Thêm metadata
3. **append: sheet** → Thêm vào Google Sheets

## Data Flow

```
File (Google Drive)
  ↓
Download
  ↓
Check Existence (HTTP API)
  ↓
Extract Content (CSV/PDF/XLSX)
  ↓
Aggregate
  ↓
Summarize (OpenAI)
  ↓
Create Embeddings (OpenAI)
  ↓
Store in Vector DB (Supabase)
```

## Error Handling

Mỗi node có output "Error" để xử lý lỗi:
- Google Drive operations → Error output
- HTTP Request → Error output
- File Extraction → Error output
- Summarization → Error output
- Vector Storage → Error output

## Configuration

Workflow được cấu hình qua:
- `config.json` → Workflow settings
- `.env` → API credentials và endpoints
- `workflow.json` → n8n workflow definition

