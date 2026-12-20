"""Offline HAR triage. Never prints paths, URLs, headers, cookies or bodies."""
import json
import math
import sys
from collections import Counter
from datetime import datetime
from hashlib import sha256


def number(value):
    return type(value) in (float, int) and math.isfinite(value) and value >= 0


def instant(raw):
    if not isinstance(raw, str):
        return None
    try:
        start = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        return start.timestamp() if start.tzinfo is not None else None
    except (ValueError, OverflowError, OSError):
        return None


def summarize(data):
    entries = data["log"]["entries"]
    if not isinstance(entries, list):
        raise ValueError
    groups = {}
    categories = Counter()
    skipped = 0
    for index, entry in enumerate(entries, 1):
        try:
            req = entry["request"]
            res = entry["response"]
            method = req["method"]
            url = req["url"]
            headers = req["headers"]
            status = res["status"]
            if (not isinstance(method, str) or not method or not isinstance(url, str)
                    or not url or not isinstance(headers, list) or type(status) is not int):
                raise ValueError
            names = set()
            for h in headers:
                if not isinstance(h["name"], str) or not isinstance(h["value"], str):
                    raise ValueError
                names.add(h["name"].lower())
        except (KeyError, TypeError, ValueError):
            skipped += 1
            continue
        if method == "OPTIONS":
            categories["options"] += 1
            continue
        if method != "GET" or "postData" in req:
            categories["other_method_or_payload"] += 1
            continue
        if "range" in names or status == 206:
            categories["range"] += 1
            continue
        if names.intersection({"if-none-match", "if-modified-since", "if-match",
                               "if-unmodified-since", "if-range"}) or status == 304:
            categories["conditional"] += 1
            continue
        if not 200 <= status < 300:
            categories["redirect_error_or_incomplete"] += 1
            continue
        categories["ordinary_successful_get"] += 1
        # Group exact captured contexts conservatively. No persistent identifier.
        signature = [url, sorted((h["name"].lower(), h["value"]) for h in headers),
                     req.get("cookies"), entry.get("pageref")]
        key = sha256(json.dumps(signature, sort_keys=True).encode()).digest()
        g = groups.setdefault(key, {"entries": [], "spans": [], "known_bytes": 0,
                                    "unknown_size": 0})
        g["entries"].append(index)
        size = res.get("_transferSize")
        if type(size) is int and size >= 0:
            g["known_bytes"] += size
        else:
            g["unknown_size"] += 1
        start = instant(entry.get("startedDateTime"))
        duration = entry.get("time")
        if start is not None and number(duration):
            g["spans"].append((start, start + duration / 1000))
    repeated = []
    for group in groups.values():
        if len(group["entries"]) < 2:
            continue
        spans = sorted(group.pop("spans"))
        active_until = -math.inf
        overlaps = 0
        for start, end in spans:
            if start < active_until and end > start:
                overlaps += 1
            active_until = max(active_until, end)
        group["timed_entries"] = len(spans)
        group["starts_during_prior_request"] = overlaps
        repeated.append(group)
    return {"total": len(entries), "invalid_entries": skipped,
            "categories": dict(categories), "repeat_candidates": repeated}


if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError
        with open(sys.argv[1], encoding="utf-8-sig") as source:
            report = summarize(json.load(source))
        print(json.dumps(report, indent=2))
    except (OSError, KeyError, TypeError, ValueError, RecursionError, OverflowError):
        sys.exit("请提供一份可读取的 HAR JSON 文件，检查 log.entries 结构和数据格式。")
