import json
import pytest
import requests
from unittest.mock import MagicMock

from src.YoutubeConfig import YouTubeConfig
from src.Youtube import Channels


@pytest.fixture
def config(tmp_path):
    return YouTubeConfig(
        api_key="test_key",
        base_url="https://www.googleapis.com/youtube/v3",
        cache_path=tmp_path / "channels" / "channel_id.json",
    )


@pytest.fixture
def mock_http_client():
    return MagicMock()


@pytest.fixture
def extractor(mock_http_client, config):
    return Channels(mock_http_client, config)


def make_response(payload: dict, raise_exc: Exception | None = None):
    resp = MagicMock()
    if raise_exc is not None:
        resp.raise_for_status.side_effect = raise_exc
    else:
        resp.raise_for_status.return_value = None
    resp.json.return_value = payload
    return resp


# --- Test _get ---
def test_get_builds_url_and_injects_api_key(extractor, mock_http_client):
    mock_http_client.get.return_value = make_response({"items": []})

    result = extractor._get({"part": "id", "forHandle": "sontungmtp"}, timeout=30)

    assert result == {"items": []}
    mock_http_client.get.assert_called_once_with(
        "https://www.googleapis.com/youtube/v3/channels",
        params={"key": "test_key", "part": "id", "forHandle": "sontungmtp"},
        timeout=30,
    )


def test_get_raises_on_http_error(extractor, mock_http_client):
    mock_http_client.get.return_value = make_response(
        {}, raise_exc=requests.HTTPError("403 Forbidden")
    )

    with pytest.raises(requests.HTTPError):
        extractor._get({"part": "id"})


# --- Test _save_json ---
def test_save_json_creates_parent_dirs_and_writes_utf8(extractor, tmp_path):
    out_file = tmp_path / "nested" / "dir" / "data.json"
    data = [{"title": "Sơn Tùng M-TP"}]

    extractor._save_json(out_file, data)

    assert out_file.exists()
    loaded = json.loads(out_file.read_text(encoding="utf-8"))
    assert loaded == data


# --- Test _load_cache ---
def test_load_cache_returns_empty_when_file_missing(extractor, tmp_path):
    assert extractor._load_cache(tmp_path / "khong_ton_tai.json") == {}


def test_load_cache_returns_empty_on_invalid_json(extractor, tmp_path):
    bad_file = tmp_path / "bad.json"
    bad_file.write_text("{json bi hong", encoding="utf-8")

    assert extractor._load_cache(bad_file) == {}


def test_load_cache_returns_empty_when_json_not_list(extractor, tmp_path):
    obj_file = tmp_path / "dict.json"
    obj_file.write_text(json.dumps({"a": 1}), encoding="utf-8")

    assert extractor._load_cache(obj_file) == {}


def test_load_cache_skips_invalid_items_and_normalizes_keys(extractor, tmp_path):
    cache_file = tmp_path / "valid.json"
    cache_file.write_text(
        json.dumps([
            {"input_handle": " @SonTungMTP ", "channel_id": "UC1"},
            {"channel_id": "UC_MISSING_HANDLE"},  # thiếu input_handle
            "not_a_dict",
        ]),
        encoding="utf-8",
    )

    result = extractor._load_cache(cache_file)

    assert list(result.keys()) == ["sontungmtp"]
    assert result["sontungmtp"]["channel_id"] == "UC1"


# --- Test _get_channel_id_by_forhandle ---
def test_get_channel_id_by_forhandle_returns_first_item(extractor, mock_http_client):
    mock_http_client.get.return_value = make_response({
        "items": [{"id": "UC111"}, {"id": "UC222"}]
    })

    item = extractor._get_channel_id_by_forhandle("@SonTungMTP")

    assert item == {"id": "UC111"}


def test_get_channel_id_by_forhandle_returns_none_when_empty(extractor, mock_http_client):
    mock_http_client.get.return_value = make_response({"items": []})

    assert extractor._get_channel_id_by_forhandle("khongtontai") is None