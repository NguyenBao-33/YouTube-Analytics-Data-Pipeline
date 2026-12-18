import os
from dataclasses import dataclass, field
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

VN_SINGER: tuple[str, ...] = (
    "dangrangto",           # Dangrangto
    "MCKOfficial",          # RPT MCK / Nger
    "tlinhOfficial",        # tlinh
    "@wrenevansoffficial",  # Wren Evans
    "HIEUTHUHAIOFFICIAL",   # HIEUTHUHAI
    "@RHYDERofficialchannel",# RHYDER
    "ObitoOfficial",        # Obito
    "LOWG",                 # Low G
    "24kRight",             # 24k.Right
    "Buitruonglinh",        # buitruonglinh
    "@GreyDST319",        # GREY D
    "hoangthaivuofficial",  # Vũ.
    "Ngot",                 # Ngọt
    "JustaTee",             # JustaTee
    "sontungmtp",           # Sơn Tùng M-TP
    "MIN",                  # MIN
    "DaLAB",                # Da LAB
    "SOOBIN",               # SOOBIN
    "Binz",                 # Binz
    "VuCatTuongOfficial",   # Vũ Cát Tường
    "AMEE",                 # AMEE
    "PhuongLyOfficial",     # Phương Ly
    "HoangDung",            # Hoàng Dũng
    "DuongDomic",           # Dương Domic
    "@nguyenhung.artist",
    "@J97imjack",
    
)

ROOT = Path(__file__).resolve().parent.parent
CHANNELS_DIR= ROOT / "channels"

@dataclass
class YouTubeConfig:
    api_key: str = field(default_factory=lambda: os.getenv("YOUTUBE_API_KEY", ""))
    base_url: str = "https://www.googleapis.com/youtube/v3"
    batch_size: int = 50
    max_pages: int | None = 2
    cache_path: Path = CHANNELS_DIR / "channel_id.json"

    def __post_init__(self) -> None:
        if not self.api_key:
            raise ValueError("Thiếu YOUTUBE_API_KEY trong file .env!")
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)