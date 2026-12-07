"""情境結束檢查 E1~E3(dsl.md 〈情境結束檢查〉):每個情境最後一律執行,三項都跑完才回報。"""

from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

CONTRACT = Path(__file__).resolve().parents[3] / "specs" / "truth" / "contracts" / "card.openapi.yaml"
_SPEC: dict | None = None


def contract() -> dict:
    global _SPEC
    if _SPEC is None:
        _SPEC = yaml.safe_load(CONTRACT.read_text(encoding="utf-8"))
    return _SPEC


def _resolve(spec: dict, node: dict) -> dict:
    while isinstance(node, dict) and "$ref" in node:
        target: object = spec
        for part in node["$ref"].removeprefix("#/").split("/"):
            target = target[part]  # type: ignore[index]
        node = {**target, **{k: v for k, v in node.items() if k != "$ref"}}  # type: ignore[arg-type]
    return node


def validate_schema(spec: dict, schema: dict, value: object, where: str = "$") -> list[str]:
    """JSON Schema 的子集:契約裡用到的 type、enum、const、required、properties、pattern、minimum、items、min/maxItems、oneOf、$ref。
    `format` 只當標註。"""
    schema = _resolve(spec, schema)
    problems: list[str] = []
    if "oneOf" in schema:
        if sum(1 for option in schema["oneOf"] if not validate_schema(spec, option, value, where)) != 1:
            problems.append(f"{where}: 不是 oneOf 裡恰好一個")
        return problems
    expected = schema.get("type")
    kinds = {
        "object": dict, "array": list, "string": str, "boolean": bool,
        "integer": int, "number": (int, float), "null": type(None),
    }
    if expected is not None:
        ok = isinstance(value, kinds[expected])
        if expected in ("integer", "number") and isinstance(value, bool):
            ok = False
        if not ok:
            return [f"{where}: 型別應為 {expected}"]
    if "enum" in schema and value not in schema["enum"]:
        problems.append(f"{where}: 不在 enum 內")
    if "const" in schema and value != schema["const"]:
        problems.append(f"{where}: 不等於 const")
    if isinstance(value, str) and "pattern" in schema and not re.search(schema["pattern"], value):
        problems.append(f"{where}: 不符 pattern")
    if isinstance(value, int) and not isinstance(value, bool) and "minimum" in schema and value < schema["minimum"]:
        problems.append(f"{where}: 小於 minimum")
    if isinstance(value, dict):
        for name in schema.get("required", []):
            if name not in value:
                problems.append(f"{where}: 缺少 {name}")
        for name, sub in schema.get("properties", {}).items():
            if name in value:
                problems += validate_schema(spec, sub, value[name], f"{where}.{name}")
    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            problems.append(f"{where}: 項數少於 minItems")
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            problems.append(f"{where}: 項數多於 maxItems")
        for index, item in enumerate(value):
            if "items" in schema:
                problems += validate_schema(spec, schema["items"], item, f"{where}[{index}]")
    return problems


def _operation(spec: dict, method: str, path: str) -> dict | None:
    bare = path.split("?", 1)[0]
    for template, item in spec["paths"].items():
        pattern = "^" + "[^/]+".join(re.escape(part) for part in re.split(r"\{[^}]+\}", template)) + "$"
        if re.match(pattern, bare) and method.lower() in item:
            return item[method.lower()]
    return None


def _expected_message(spec: dict, code: str, festival_name: str | None) -> str | None:
    text = spec["components"]["schemas"]["Error"]["properties"]["code"]["x-messages"].get(code)
    if text is None or "<節日名稱>" not in text:
        return text
    text = re.sub(r"(?:(?:\(|（)例如.*(?:\)|）))$", "", text)
    return text.replace("<節日名稱>", festival_name or "")


def check_contract(exchanges, festival_name: str | None) -> list[str]:
    """E1:每個回應的狀態碼、本文與單值 enum 標頭都照契約。"""
    spec = contract()
    problems: list[str] = []
    for exchange in exchanges:
        label = f"{exchange.method} {exchange.path.split('?', 1)[0]} -> {exchange.status}"
        operation = _operation(spec, exchange.method, exchange.path)
        if operation is None:
            problems.append(f"E1 {label}: 契約沒有這個操作")
            continue
        response = operation["responses"].get(str(exchange.status))
        if response is None:
            problems.append(f"E1 {label}: 狀態碼不是這個操作宣告過的")
            continue
        response_headers = {name.lower(): value for name, value in exchange.response_headers.items()}
        for name, declared in response.get("headers", {}).items():
            declared = _resolve(spec, declared)
            allowed = declared.get("schema", {}).get("enum", [])
            if len(allowed) == 1:
                actual = response_headers.get(name.lower())
                if actual != allowed[0]:
                    problems.append(f"E1 {label}: 標頭 {name} 應為宣告的單一值")
        content = response.get("content", {})
        if "application/json" not in content:
            continue
        try:
            body = json.loads(exchange.response_body)
        except ValueError:
            problems.append(f"E1 {label}: 本文不是 JSON")
            continue
        for issue in validate_schema(spec, content["application/json"]["schema"], body):
            problems.append(f"E1 {label}: {issue}")
        if isinstance(body, dict) and "code" in body and "message" in body and exchange.status >= 400:
            expected = _expected_message(spec, body["code"], festival_name)
            if body["message"] != expected:
                problems.append(f"E1 {label}: message 不是 {body['code']} 的契約原文")
    return problems


def check_no_exceptions(app_errors) -> list[str]:
    """E2:測試用 app 記下的未處理例外數為 0。"""
    if app_errors:
        kinds = ", ".join(type(error).__name__ for error in app_errors)
        return [f"E2 伺服器有 {len(app_errors)} 個未處理例外({kinds})"]
    return []


def check_source_not_leaked(exchanges, source_hashes: list[str]) -> list[str]:
    """E3:回應不含用過的來源位址;creation_logs.source_hash 是 64 位小寫十六進位字元、不等於原始位址。"""
    addresses = {
        exchange.request_headers[name]
        for exchange in exchanges
        for name in exchange.request_headers
        if name.lower() == "cf-connecting-ip"
    }
    problems: list[str] = []
    for exchange in exchanges:
        haystack = exchange.response_body + "\n" + "\n".join(
            f"{name}: {value}" for name, value in exchange.response_headers.items()
        )
        for address in addresses:
            if address in haystack:
                problems.append(f"E3 {exchange.method} {exchange.path} 的回應帶出了來源位址")
    for value in source_hashes:
        if not re.fullmatch(r"[0-9a-f]{64}", value):
            problems.append("E3 creation_logs.source_hash 不是 64 個小寫十六進位字元")
        if value in addresses:
            problems.append("E3 creation_logs.source_hash 等於原始位址")
    return problems
