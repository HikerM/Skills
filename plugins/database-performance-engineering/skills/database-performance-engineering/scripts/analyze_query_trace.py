#!/usr/bin/env python3
"""离线分析脱敏 JSONL 请求轨迹, 只输出摘要和统计, 不连接数据库."""

import argparse
import hashlib
import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path


class TraceError(Exception):
    """错误只包含固定说明和行号, 不带输入值."""

    def __init__(self, line, message):
        self.line = line
        self.message = message
        super().__init__(message)


class InvalidNumber(ValueError):
    pass


def reject_constant(_value):
    raise InvalidNumber()


def finite_json_float(value):
    number = float(value)
    if not math.isfinite(number):
        raise InvalidNumber()
    return number


def required_string(record, key, line):
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise TraceError(line, f"{key} 必须是非空字符串")
    return value


def duration(record, key, line, required=False):
    if key not in record:
        if required:
            raise TraceError(line, f"缺少 {key}")
        return None
    value = record[key]
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TraceError(line, f"{key} 必须是有限非负数值")
    try:
        number = float(value)
    except (OverflowError, ValueError):
        raise TraceError(line, f"{key} 超出有限数值范围") from None
    if not math.isfinite(number) or number < 0:
        raise TraceError(line, f"{key} 必须是有限非负数值")
    return number


def row_count(record, key, line):
    if key not in record:
        return None
    value = record[key]
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise TraceError(line, f"{key} 必须是非负整数")
    return value


def digest(value, registry, line):
    try:
        full = hashlib.sha256(value.encode("utf-8")).hexdigest()
    except UnicodeEncodeError:
        raise TraceError(line, "字符串含无效 Unicode 字符") from None
    short = full[:12]
    previous = registry.get(short)
    if previous is not None and previous != full:
        raise TraceError(line, "摘要前缀冲突, 请拆分输入后分析")
    registry[short] = full
    return short


@dataclass
class QueryGroup:
    durations: list = field(default_factory=list)
    rows_examined: list = field(default_factory=list)
    rows_returned: list = field(default_factory=list)


@dataclass
class Request:
    line: int
    operation_id: str = None
    has_request_record: bool = False
    elapsed_ms: float = None
    groups: dict = field(default_factory=dict)


def read_trace(path):
    requests = {}
    registries = {key: {} for key in ("request", "operation", "fingerprint")}
    records = {"request": 0, "query": 0}
    with path.open("rb") as stream:
        for line_number, raw in enumerate(stream, 1):
            try:
                # 只在文件开头接受 UTF-8 BOM, 物理行号保持不变.
                text = raw.decode("utf-8-sig" if line_number == 1 else "utf-8")
            except UnicodeDecodeError:
                raise TraceError(line_number, "内容不是有效 UTF-8") from None
            if not text.strip():
                continue
            try:
                record = json.loads(
                    text, parse_constant=reject_constant, parse_float=finite_json_float
                )
            except InvalidNumber:
                raise TraceError(line_number, "JSON 包含 NaN/Infinity 或溢出的数值") from None
            except (ValueError, RecursionError):
                raise TraceError(line_number, "JSON 格式无效或嵌套过深") from None
            if not isinstance(record, dict):
                raise TraceError(line_number, "每行必须是 JSON 对象")
            kind = record.get("type")
            if kind not in ("request", "query"):
                raise TraceError(line_number, "type 必须为 request 或 query")
            request_id = digest(
                required_string(record, "request_id", line_number),
                registries["request"],
                line_number,
            )
            operation_id = None
            if "operation" in record:
                operation_id = digest(
                    required_string(record, "operation", line_number),
                    registries["operation"],
                    line_number,
                )
            request = requests.setdefault(request_id, Request(line=line_number))
            request.line = line_number
            if operation_id is not None:
                if request.operation_id not in (None, operation_id):
                    raise TraceError(line_number, "同一 request_id 的 operation 不一致")
                request.operation_id = operation_id
            if kind == "request":
                if request.has_request_record:
                    raise TraceError(line_number, "同一 request_id 出现重复 request 记录")
                request.has_request_record = True
                request.elapsed_ms = duration(record, "elapsed_ms", line_number)
            else:
                query_duration = duration(record, "duration_ms", line_number, required=True)
                fingerprint_id = digest(
                    required_string(record, "fingerprint", line_number),
                    registries["fingerprint"],
                    line_number,
                )
                examined = row_count(record, "rows_examined", line_number)
                returned = row_count(record, "rows_returned", line_number)
                group = request.groups.setdefault(fingerprint_id, QueryGroup())
                group.durations.append(query_duration)
                group.rows_examined.append(examined)
                group.rows_returned.append(returned)
            records[kind] += 1
    if not records["request"] and not records["query"]:
        raise TraceError(1, "数据缺失: 文件没有 request/query 记录")
    return requests, records


def percentiles(values, unknown_count=0):
    ordered = sorted(values)
    result = {"known_count": len(ordered), "unknown_count": unknown_count}
    for percentile in (50, 95, 99):
        # 最近秩: ceil(p * n / 100), 使用整数运算避免分位位置舍入.
        rank = (percentile * len(ordered) + 99) // 100
        result[f"p{percentile}"] = ordered[rank - 1] if ordered else None
    return result


def sum_ms(values, line):
    try:
        total = math.fsum(values)
    except OverflowError:
        raise TraceError(line, "耗时汇总超出有限数值范围") from None
    if not math.isfinite(total):
        raise TraceError(line, "耗时汇总超出有限数值范围")
    return total


def rows_summary(values):
    known = [value for value in values if value is not None]
    return {
        "known_query_count": len(known),
        "unknown_query_count": len(values) - len(known),
        "known_sum": sum(known) if known else None,
    }


def summarize(entries):
    durations = []
    elapsed = []
    counts = []
    rows_examined = []
    rows_returned = []
    request_records = 0
    repeated_requests = 0
    for _request_id, request in entries:
        current = [value for group in request.groups.values() for value in group.durations]
        durations.extend(current)
        counts.append(len(current))
        if request.elapsed_ms is not None:
            elapsed.append(request.elapsed_ms)
        request_records += int(request.has_request_record)
        repeated_requests += int(any(len(group.durations) > 1 for group in request.groups.values()))
        for group in request.groups.values():
            rows_examined.extend(group.rows_examined)
            rows_returned.extend(group.rows_returned)
    return {
        "request_count": len(entries),
        "request_record_count": request_records,
        "requests_without_request_record": len(entries) - request_records,
        "requests_with_repeated_fingerprint_candidates": repeated_requests,
        "query_count": len(durations),
        "sql_sum_ms": sum_ms(durations, entries[-1][1].line),
        "query_count_per_request": percentiles(counts),
        "statement_duration_ms": percentiles(durations),
        "request_elapsed_ms": percentiles(elapsed, len(entries) - len(elapsed)),
        "rows_examined": rows_summary(rows_examined),
        "rows_returned": rows_summary(rows_returned),
    }


def make_report(requests, records):
    per_request = []
    operations = {}
    for request_id, request in requests.items():
        durations = [value for group in request.groups.values() for value in group.durations]
        candidates = []
        for fingerprint_id, group in request.groups.items():
            if len(group.durations) > 1:
                candidates.append({
                    "fingerprint_sha256_12": fingerprint_id,
                    "query_count": len(group.durations),
                    "sql_sum_ms": sum_ms(group.durations, request.line),
                    "rows_examined": rows_summary(group.rows_examined),
                    "rows_returned": rows_summary(group.rows_returned),
                })
        candidates.sort(key=lambda item: (-item["query_count"], item["fingerprint_sha256_12"]))
        per_request.append({
            "request_id_sha256_12": request_id,
            "operation_sha256_12": request.operation_id,
            "has_request_record": request.has_request_record,
            "query_count": len(durations),
            "sql_sum_ms": sum_ms(durations, request.line),
            "request_elapsed_ms": request.elapsed_ms,
            "statement_duration_ms": percentiles(durations),
            "repeated_fingerprint_candidates": candidates,
        })
        operations.setdefault(request.operation_id, []).append((request_id, request))
    return {
        "schema_version": 1,
        "notes": {
            "input": "离线处理输入记录, 不连接数据库, 不推断采集完整性或 SQL 批量条数.",
            "sql_sum_ms": "所有 query.duration_ms 的和. 串行时也不等于请求总耗时; 并行/重叠时可大于请求总耗时.",
            "request_elapsed_ms": "仅使用 request.elapsed_ms. 缺失为 null 并排除耗时分位数, 不用 SQL 耗时替代.",
            "percentiles": "最近秩算法: 将已知值升序排序, 取 ceil(p * n / 100) 位, 空样本为 null.",
            "repeated_fingerprints": "仅为重复执行候选, 不能据此断定 N+1. 需调用链、循环与输入规模证据.",
            "privacy": "请求标识、operation 和 fingerprint 均只输出 SHA-256 前 12 位. operation 仍须在采集端使用静态模板.",
        },
        "input_records": records,
        "summary": summarize(list(requests.items())),
        "requests": per_request,
        "by_operation": [
            {"operation_sha256_12": operation_id, **summarize(entries)}
            for operation_id, entries in operations.items()
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="UTF-8 JSONL 输入文件")
    parser.add_argument("--output", type=Path, help="将同一 JSON 报表另存到文件")
    args = parser.parse_args()
    try:
        if args.output is not None and args.input.resolve() == args.output.resolve():
            print("错误: 输入与输出不能是同一个文件", file=sys.stderr)
            return 2
        requests, records = read_trace(args.input)
        rendered = json.dumps(make_report(requests, records), ensure_ascii=False, allow_nan=False, indent=2) + "\n"
        if args.output is not None:
            args.output.write_text(rendered, encoding="utf-8")
    except TraceError as error:
        print(f"第 {error.line} 行: {error.message}", file=sys.stderr)
        return 2
    except (OSError, ValueError, OverflowError):
        # 不打印异常原文, 避免文件路径/输入内容进入错误信息.
        print("错误: 无法读取输入、写入输出或编码报表; 请检查文件及数据范围", file=sys.stderr)
        return 2
    sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
