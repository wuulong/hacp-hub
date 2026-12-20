"""HACP Thin Client CLI (hacp_cli.py).

供外部 Agentic AI (如 Goose) 或開發者呼叫遠端 HACP Gateway。
設定檔：~/.hacp/config.json
快取檔：~/.hacp/cache.json
"""

import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional

import httpx
import typer

app = typer.Typer(help="HACP Client CLI：探索並執行遠端 HACP 能力")

HACP_HOME = Path.home() / ".hacp"
CONFIG_PATH = HACP_HOME / "config.json"
CACHE_PATH = HACP_HOME / "cache.json"
DEFAULT_ENDPOINT = "http://127.0.0.1:8000"


def _load_json(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_json(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _get_client_cfg() -> Dict[str, str]:
    cfg = _load_json(CONFIG_PATH)
    api_key = cfg.get("api_key")
    endpoint = cfg.get("endpoint", DEFAULT_ENDPOINT).rstrip("/")
    if not api_key:
        typer.echo("❌ 尚未設定 API Key，請先執行：hacp_cli.py auth --key <KEY>", err=True)
        raise typer.Exit(code=1)
    return {"api_key": api_key, "endpoint": endpoint}


def _headers(api_key: str) -> Dict[str, str]:
    return {"Authorization": f"Bearer {api_key}"}


@app.command("auth")
def cmd_auth(
    key: str = typer.Option(..., "--key", "-k", help="HACP API Key"),
    endpoint: str = typer.Option(DEFAULT_ENDPOINT, "--endpoint", "-e", help="HACP Gateway URL"),
) -> None:
    """設定 API Key 與 Gateway 端點。"""
    _save_json(CONFIG_PATH, {"api_key": key.strip(), "endpoint": endpoint.rstrip("/")})
    typer.echo(json.dumps({"status": "ok", "config_path": str(CONFIG_PATH), "endpoint": endpoint.rstrip("/")}, ensure_ascii=False))


@app.command("status")
def cmd_status(
    endpoint: Optional[str] = typer.Option(None, "--endpoint", "-e", help="覆寫 Gateway URL"),
) -> None:
    """檢查 HACP Gateway 連線狀態。"""
    cfg = _load_json(CONFIG_PATH)
    url = (endpoint or cfg.get("endpoint") or DEFAULT_ENDPOINT).rstrip("/")
    resp = httpx.get(f"{url}/v1/status", timeout=10.0)
    resp.raise_for_status()
    typer.echo(json.dumps(resp.json(), ensure_ascii=False, indent=2))


@app.command("list")
def cmd_list() -> None:
    """列出所有可用的遠端能力（免費）。"""
    cfg = _get_client_cfg()
    resp = httpx.get(f"{cfg['endpoint']}/v1/capabilities", headers=_headers(cfg["api_key"]), timeout=15.0)
    resp.raise_for_status()
    typer.echo(json.dumps(resp.json(), ensure_ascii=False, indent=2))


@app.command("search")
def cmd_search(
    keyword: str = typer.Argument(..., help="搜尋能力的關鍵字（如：法規、藥品、農業）"),
) -> None:
    """依關鍵字搜尋遠端能力，並顯示對應的參數 Schema 與範例（免費）。"""
    cfg = _get_client_cfg()
    resp = httpx.get(
        f"{cfg['endpoint']}/v1/capabilities/search",
        params={"q": keyword},
        headers=_headers(cfg["api_key"]),
        timeout=15.0,
    )
    resp.raise_for_status()
    typer.echo(json.dumps(resp.json(), ensure_ascii=False, indent=2))


@app.command("schema")
def cmd_schema(
    capability_id: str = typer.Argument(..., help="能力 ID"),
    subcommand: Optional[str] = typer.Argument(None, help="選用：指定子命令名稱"),
    all_subcommands: bool = typer.Option(False, "--all", help="回傳所有子命令的完整 Schema"),
) -> None:
    """查詢單一能力的分層 Schema（GET /v1/capabilities/{id}/schema）。"""
    cfg = _get_client_cfg()
    params: Dict[str, Any] = {}
    if subcommand:
        params["subcommand"] = subcommand
    elif all_subcommands:
        params["include_subcommands"] = "true"
    resp = httpx.get(
        f"{cfg['endpoint']}/v1/capabilities/{capability_id}/schema",
        headers=_headers(cfg["api_key"]),
        params=params,
        timeout=15.0,
    )
    resp.raise_for_status()
    typer.echo(json.dumps(resp.json(), ensure_ascii=False, indent=2))


@app.command("discover")
def cmd_discover(
    capability_id: str = typer.Argument(..., help="能力 ID"),
    refresh: bool = typer.Option(False, "--refresh", "-r", help="忽略本地快取，強制向伺服器重新查詢"),
) -> None:
    """查詢指定能力的完整 Schema 與範例（免費，支援本地快取）。"""
    cache = _load_json(CACHE_PATH)
    if not refresh and capability_id in cache:
        typer.echo(json.dumps({"cached": True, "capability": cache[capability_id]}, ensure_ascii=False, indent=2))
        return

    cfg = _get_client_cfg()
    resp = httpx.post(
        f"{cfg['endpoint']}/v1/discover",
        headers=_headers(cfg["api_key"]),
        json={"capability_id": capability_id},
        timeout=15.0,
    )
    resp.raise_for_status()
    data = resp.json()
    cache[capability_id] = data["capability"]
    _save_json(CACHE_PATH, cache)
    typer.echo(json.dumps(data, ensure_ascii=False, indent=2))


@app.command("exec")
def cmd_exec(
    capability_id: str = typer.Argument(..., help="能力 ID"),
    params: str = typer.Option("{}", "--params", "-p", help="JSON 格式的執行參數"),
    max_items: int = typer.Option(0, "--max-items", "-m", help="限制回傳陣列最大筆數 (0 表示不限制)"),
    grep: Optional[str] = typer.Option(None, "--grep", "-g", help="依關鍵字過濾回傳陣列中的項目"),
    stdin: bool = typer.Option(False, "--stdin", help="從 stdin 讀取前一個 hacp_cli 輸出的 JSON 作為參數來源"),
    from_field: str = typer.Option("", "--from-field", help="從 stdin result.data 第一筆萃取的欄位名稱（留空則自動偵測）"),
    param_key: str = typer.Option("keyword", "--param-key", help="將萃取的值填入目標能力的參數鍵名"),
) -> None:
    """執行指定能力（會依能力定價扣除點數）。"""
    try:
        parsed_params = json.loads(params)
    except json.JSONDecodeError as exc:
        typer.echo(f"❌ --params 不是合法的 JSON：{exc}", err=True)
        raise typer.Exit(code=1)

    if stdin and not sys.stdin.isatty():
        raw_in = sys.stdin.read().strip()
        if raw_in:
            try:
                in_obj = json.loads(raw_in)
                in_data = in_obj.get("result", {}).get("data") if isinstance(in_obj, dict) and "result" in in_obj else in_obj
                first_item = in_data[0] if isinstance(in_data, list) and in_data else in_data
                extracted = None
                if isinstance(first_item, dict):
                    if from_field and from_field in first_item:
                        extracted = first_item[from_field]
                    else:
                        for k in ("canonical_name", "primary_name", "title", "name", "keyword", "entity_id"):
                            if k in first_item and first_item[k]:
                                extracted = first_item[k]
                                break
                elif isinstance(first_item, str):
                    extracted = first_item
                if extracted is not None and param_key not in parsed_params:
                    parsed_params[param_key] = str(extracted)
            except json.JSONDecodeError as exc:
                typer.echo(f"❌ stdin 不是合法的 JSON：{exc}", err=True)
                raise typer.Exit(code=1)

    cfg = _get_client_cfg()
    resp = httpx.post(
        f"{cfg['endpoint']}/v1/exec",
        headers=_headers(cfg["api_key"]),
        json={"capability_id": capability_id, "params": parsed_params},
        timeout=45.0,
    )
    if resp.status_code >= 400:
        typer.echo(resp.text, err=True)
        raise typer.Exit(code=1)
    payload = resp.json()
    data = payload.get("result", {}).get("data")
    if grep:
        kw = grep.lower()
        if isinstance(data, list):
            data = [item for item in data if kw in json.dumps(item, ensure_ascii=False).lower()]
            payload["result"]["data"] = data
        elif isinstance(data, dict) and isinstance(data.get("samples"), list):
            data["samples"] = [item for item in data["samples"] if kw in json.dumps(item, ensure_ascii=False).lower()]
    if max_items > 0:
        if isinstance(data, list):
            payload["result"]["data"] = data[:max_items]
        elif isinstance(data, dict) and isinstance(data.get("samples"), list):
            data["samples"] = data["samples"][:max_items]
    typer.echo(json.dumps(payload, ensure_ascii=False, indent=2))


@app.command("usage")
def cmd_usage() -> None:
    """查詢目前點數餘額與近期用量（免費）。"""
    cfg = _get_client_cfg()
    resp = httpx.get(f"{cfg['endpoint']}/v1/usage", headers=_headers(cfg["api_key"]), timeout=15.0)
    resp.raise_for_status()
    typer.echo(json.dumps(resp.json(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    app()
