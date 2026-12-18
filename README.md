# YouTube Pipeline

Pipeline thu thập dữ liệu kênh YouTube của các nghệ sĩ Việt Nam sử dụng **YouTube Data API v3**, có hỗ trợ caching bằng JSON để tiết kiệm quota, ghi log ra file, truyền tham số qua CLI và unit test offline bằng `pytest`.

## Tính năng hiện tại

- **Cấu hình linh hoạt (`YouTubeConfig`)**: Đọc `YOUTUBE_API_KEY` từ file `.env`, tự động tạo thư mục lưu cache.
- **Kiến trúc hướng đối tượng (`YoutubeExtractor` / `Channels`)**:
  - Lớp trừu tượng `YoutubeExtractor` (`ABC`) dùng chung logic gọi HTTP GET (`_get`) và lưu JSON (`_save_json`).
  - Lớp `Channels` kế thừa để lấy thông tin kênh qua `forHandle`: `channel_id`, `title`, `uploads_playlist_id`, `viewCount`, `videoCount`, `subscriberCount`.
  - Hỗ trợ **cơ chế cache JSON** (`channels/channel_id.json`): bỏ qua các handle đã lấy thành công (0 quota), chỉ gọi API cho handle mới và tự động lưu ngay sau khi lấy xong.
  - Chuẩn hóa handle (bỏ khoảng trắng, ký tự `@`, chuyển chữ thường).
  - Xử lý an toàn các trường hợp kênh không tồn tại, ẩn `subscriberCount`, file JSON lỗi hoặc lỗi mạng.
- **CLI & Logging (`main.py`)**: Hỗ trợ `argparse` (`--handles`, `--cache`, `--log-level`, `--log-file`) và tự động ghi log đồng thời ra terminal và file `logs/pipeline.log`.
- **Unit Test (`tests/`)**: Đầy đủ test offline bằng `pytest` + `unittest.mock` (không tốn quota API).

## Cấu trúc thư mục

```text
Youtube-pipeline/
├── channels/
│   └── channel_id.json          # Cache thông tin kênh đã lấy (tự động tạo)
├── logs/
│   └── pipeline.log             # File log mặc định (tự động tạo)
├── src/
│   ├── Http_Client.py           # HTTP session wrapper
│   ├── YoutubeConfig.py         # Cấu hình API, đường dẫn & danh sách VN_SINGER
│   └── Youtube.py               # YoutubeExtractor (ABC) & Channels
├── tests/
│   ├── test_channels_extractor.py
│   ├── test_main.py
│   └── test_youtube_config.py
├── main.py                      # Điểm chạy chính (CLI + logging)
├── .env                         # Chứa YOUTUBE_API_KEY (không commit lên git)
└── README.md