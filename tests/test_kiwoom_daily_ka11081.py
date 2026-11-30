# -*- coding: utf-8 -*-
"""키움 ``ka11081``(정규장 일봉) 조회·파싱 단위 테스트."""
from __future__ import annotations

from typing import Any, Dict, List
from unittest.mock import MagicMock, patch

import pandas as pd

from core import kiwoom_daily_bars as kdb


def test_extract_chart_list_prefers_result_list() -> None:
    """ka11081 공식 키 ``result_list`` 를 우선한다."""
    data: Dict[str, Any] = {
        "other": [{"cur_prc": "1", "dt": "20260918"}],
        "result_list": [
            {
                "cur_prc": "261000",
                "open_pric": "260000",
                "high_pric": "262000",
                "low_pric": "259000",
                "trde_qty": "100",
                "dt": "20260918",
            }
        ],
        "return_code": 0,
    }
    rows = kdb._extract_chart_list(data)
    assert len(rows) == 1
    assert rows[0]["cur_prc"] == "261000"


def test_fetch_ka11081_uses_api_id_and_parses_result_list() -> None:
    """``api_id=ka11081`` 헤더 + result_list OHLC 파싱."""
    payload = {
        "stk_cd": "005930",
        "result_list": [
            {
                "cur_prc": "261000",
                "open_pric": "258000",
                "high_pric": "262000",
                "low_pric": "257500",
                "trde_qty": "1000",
                "dt": "20260918",
            },
            {
                "cur_prc": "252500",
                "open_pric": "251000",
                "high_pric": "253000",
                "low_pric": "250000",
                "trde_qty": "900",
                "dt": "20260917",
            },
        ],
        "return_code": 0,
        "return_msg": "ok",
    }
    mock_res = MagicMock()
    mock_res.status_code = 200
    mock_res.content = b"{}"
    mock_res.json.return_value = payload
    mock_res.headers = {"cont-yn": "N", "next-key": ""}
    mock_res.text = ""

    with patch.object(kdb.requests, "post", return_value=mock_res) as post:
        df = kdb.fetch_kiwoom_regular_daily_ohlcv_dataframe(
            "005930",
            "tok",
            min_date="2026-09-17",
            max_date="2026-09-18",
            min_request_interval_sec=0.0,
            page_delay_sec=0.0,
        )

    assert not df.empty
    assert len(df) == 2
    assert float(df.iloc[-1]["Close"]) == 261000.0
    call_kw = post.call_args
    headers = call_kw.kwargs.get("headers") or call_kw[1].get("headers")
    assert headers["api-id"] == kdb.API_ID_DAILY_REGULAR


def test_fetch_default_api_id_is_ka10081() -> None:
    """기본 조회는 애프터 포함 ``ka10081``."""
    payload: Dict[str, Any] = {
        "stk_dt_pole_chart_qry": [
            {
                "cur_prc": "260000",
                "open_pric": "258000",
                "high_pric": "262000",
                "low_pric": "257500",
                "trde_qty": "1000",
                "dt": "20260918",
            }
        ],
        "return_code": 0,
    }
    mock_res = MagicMock()
    mock_res.status_code = 200
    mock_res.content = b"{}"
    mock_res.json.return_value = payload
    mock_res.headers = {"cont-yn": "N", "next-key": ""}
    mock_res.text = ""

    with patch.object(kdb.requests, "post", return_value=mock_res) as post:
        df = kdb.fetch_kiwoom_daily_ohlcv_dataframe(
            "005930",
            "tok",
            min_date="2026-09-18",
            max_date="2026-09-18",
            min_request_interval_sec=0.0,
            page_delay_sec=0.0,
        )

    assert not df.empty
    headers = post.call_args.kwargs.get("headers") or post.call_args[1].get("headers")
    assert headers["api-id"] == kdb.API_ID_DAILY
