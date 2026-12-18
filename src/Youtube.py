import json
import logging
from abc import ABC, abstractmethod
from pathlib import Path
import requests

logger = logging.getLogger(__name__)


class YoutubeExtractor(ABC):
    def __init__(self, http_client, youtube_config, endpoint: str):
        self.endpoint = endpoint.strip("/")
        self.http_client = http_client
        self.config = youtube_config

    def _get(self, params: dict, timeout: int = 50) -> dict:
        url = f"{self.config.base_url}/{self.endpoint}"
        query = {"key": self.config.api_key, **params}
        logger.debug("GET %s | params=%s", url, {k: v for k, v in query.items() if k != "key"})
        response = self.http_client.get(url, params=query, timeout=timeout)
        response.raise_for_status()
        return response.json()

    def _save_json(self, path: Path, data: list | dict) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    @abstractmethod
    def extract(self, *args, **kwargs):
        """Phương thức chính bắt buộc các class con phải triển khai."""


class Channels(YoutubeExtractor):
    def __init__(self, http_client, youtube_config):
        super().__init__(http_client, youtube_config, endpoint="channels")

    def _normalize_handle(self, handle: str) -> str:
        return handle.strip().lstrip("@").replace(" ", "").lower()

    def _load_cache(self, cache_path: Path) -> dict[str, dict]:
        if not cache_path.exists():
            return {}

        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except json.JSONDecodeError:
            logger.warning("File cache %s bị lỗi JSON, khởi tạo cache rỗng.", cache_path)
            return {}

        if not isinstance(data, list):
            return {}

        return {
            self._normalize_handle(item["input_handle"]): item
            for item in data
            if isinstance(item, dict) and "input_handle" in item
        }

    def _get_channel_id_by_forhandle(self, handle: str) -> dict | None:
        data = self._get({
            "part": "id,snippet,contentDetails,statistics",
            "forHandle": self._normalize_handle(handle),
        })
        items = data.get("items", [])
        return items[0] if items else None

    def extract(
        self, handles: list[str], cache_file: str | Path | None = None
    ) -> tuple[list[dict], list[dict]]:
        cache_path = (
            Path(cache_file)
            if cache_file is not None
            else Path(self.config.cache_path)
        )
        cache = self._load_cache(cache_path)
        failed = []
        new_count = 0

        for raw_handle in handles:
            norm_handle = self._normalize_handle(raw_handle)

            if norm_handle in cache:
                logger.info("[SKIP] %s (đã có sẵn trong cache)", raw_handle)
                continue

            try:
                item = self._get_channel_id_by_forhandle(norm_handle)

                if not item:
                    failed.append({
                        "handle": raw_handle,
                        "reason": "Không tìm thấy kênh.",
                    })
                    logger.warning("[MISS] %s -> Không tìm thấy!", raw_handle)
                    continue

                stats = item.get("statistics", {})
                cache[norm_handle] = {
                    "input_handle": raw_handle,
                    "channel_id": item["id"],
                    "title": item["snippet"]["title"],
                    "uploads_playlist_id": (
                        item["contentDetails"]["relatedPlaylists"]["uploads"]
                    ),
                    "viewCount": stats.get("viewCount"),
                    "videoCount": stats.get("videoCount"),
                    "subscriberCount": stats.get("subscriberCount"),
                }
                new_count += 1
                logger.info("[OK] %s -> %s", raw_handle, item["id"])

            except requests.RequestException as e:
                failed.append({
                    "handle": raw_handle,
                    "reason": f"Lỗi API/Mạng: {e}",
                })
                logger.error("[ERR] %s -> %s", raw_handle, e)

        if new_count > 0:
            self._save_json(cache_path, list(cache.values()))
            logger.info("[SAVED] Đã lưu thêm %d kênh mới vào %s", new_count, cache_path)

        if failed:
            logger.warning("Có %d handle lỗi cần sửa lại:", len(failed))
            for err in failed:
                logger.warning("  - %s: %s", err["handle"], err["reason"])
        else:
            logger.info("[DONE] Toàn bộ %d handle đều đã có trong cache!", len(handles))

        return list(cache.values()), failed