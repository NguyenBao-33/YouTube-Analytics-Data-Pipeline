import sys
from unittest.mock import MagicMock, patch

import main as main_module
import logging
import main as main_module


def test_setup_logging_creates_log_file(tmp_path):
    log_file = tmp_path / "logs" / "run.log"

    # Reset handlers cũ để basicConfig có tác dụng trong pytest
    root_logger = logging.getLogger()
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    main_module.setup_logging(level="DEBUG", log_file=str(log_file))
    logging.getLogger("test_logger").debug("xin chao log")

    assert log_file.exists()
    assert "xin chao log" in log_file.read_text(encoding="utf-8")

def test_parse_args_defaults(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["main.py"])
    args = main_module.parse_args()

    assert args.handles is None
    assert args.cache is None
    assert args.log_level == "INFO"
    assert args.log_file == "logs/pipeline.log"


def test_parse_args_custom(monkeypatch, tmp_path):
    cache_file = tmp_path / "custom.json"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "main.py",
            "--handles", "sontungmtp", "MCKOfficial",
            "--cache", str(cache_file),
            "--log-level", "DEBUG",
            "--log-file", "logs/test.log",
        ],
    )
    args = main_module.parse_args()

    assert args.handles == ["sontungmtp", "MCKOfficial"]
    assert args.cache == cache_file
    assert args.log_level == "DEBUG"
    assert args.log_file == "logs/test.log"


def test_main_runs_and_closes_http_client(monkeypatch, tmp_path):
    cache_file = tmp_path / "cache.json"
    monkeypatch.setattr(
        sys,
        "argv",
        ["main.py", "--handles", "sontungmtp", "--cache", str(cache_file)],
    )

    mock_http = MagicMock()
    mock_extractor = MagicMock()
    mock_extractor.extract.return_value = ([{"channel_id": "UC123"}], [])

    with (
        patch.object(main_module, "YouTubeConfig") as mock_config_cls,
        patch.object(main_module, "HttpClient", return_value=mock_http),
        patch.object(main_module, "Channels", return_value=mock_extractor),
    ):
        mock_config_cls.return_value.cache_path = cache_file
        main_module.main()

    mock_extractor.extract.assert_called_once_with(
        handles=["sontungmtp"],
        cache_file=cache_file,
    )
    mock_http.close.assert_called_once()