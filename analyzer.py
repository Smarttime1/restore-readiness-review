"""محرّك مراجعة دفاعي محلي من SMART TIME."""

from collections import Counter

from datetime import datetime, timezone, timedelta

import ipaddress

import json

import re

def _constant(_):
    raise ValueError("قيم الأرقام غير المحدودة أو NaN غير مدعومة.")

def _object_pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("أحد كائنات JSON يحوي مفتاحاً مكرراً.")
        out[key] = value
    return out

def _json(text):
    try:
        value = json.loads(text, parse_constant=_constant, object_pairs_hook=_object_pairs)
    except (json.JSONDecodeError, RecursionError) as exc:
        raise ValueError("المدخل ليس JSON صالحاً أو يتجاوز عمق التداخل المقبول.") from exc
    return _object(value)

def _object(value):
    if not isinstance(value, dict):
        raise ValueError("توقعت كائن JSON.")
    return value

def _list(value):
    if not isinstance(value, list):
        raise ValueError("توقعت مصفوفة JSON.")
    if len(value) > 10000:
        raise ValueError("المصفوفة تتجاوز 10,000 عنصر.")
    return value

def _object_list(value):
    return [_object(item) for item in _list(value)]

def _boolean(value):
    if type(value) is not bool:
        raise ValueError("أحد الحقول المطلوبة يجب أن يكون true أو false.")
    return value

def _bounded_int(value, minimum, maximum):
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(f"أحد الحقول ليس عدداً صحيحاً بين {minimum} و{maximum}.")
    return value

def _timestamp(value):
    if not isinstance(value, str) or not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?(?:Z|[+-][0-9]{2}:[0-9]{2})", value
    ):
        raise ValueError("التوقيت يجب أن يكون ISO 8601 مع T ومنطقة زمنية (مثال: 2026-07-01T00:00:00Z).")
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)
    except (ValueError, OverflowError) as exc:
        raise ValueError("توقيت غير صالح.") from exc

def _optional_timestamp(data, key):
    return None if data.get(key) is None else _timestamp(data[key])

def _check_nonfuture(t, now):
    if t is not None and t > now:
        raise ValueError("توقيت تاريخي مسجل بعد as_of.")

def _utc(t):
    return t.isoformat().replace("+00:00", "Z")

def _f(severity, message, fix):
    return {"severity": severity, "message": message, "fix": fix}

class _Review:
    """Keep full finding counts and prioritize severity when viewer output is bounded."""
    _LEVELS = {"info": 0, "low": 1, "medium": 2, "high": 3}
    def __init__(self):
        self.findings = []
        self.total = 0
        self.severity_counts = Counter()

    def flag(self, severity, message, fix):
        self.total += 1
        self.severity_counts[severity] += 1
        item = _f(severity, message, fix)
        if len(self.findings) < 60:
            self.findings.append(item)
        else:
            weakest = min(self._LEVELS[f["severity"]] for f in self.findings)
            if self._LEVELS[severity] > weakest:
                for i in range(len(self.findings) - 1, -1, -1):
                    if self._LEVELS[self.findings[i]["severity"]] == weakest:
                        self.findings.pop(i)
                        self.findings.append(item)
                        break

    def result(self, summary, **details):
        return {"summary": summary, "findings": self.findings,
                "details": {"total_findings": self.total, "shown_findings": len(self.findings),
                            "severity_counts": dict(self.severity_counts), **details}}

def _backup(text):
    data = _json(text)
    now = _timestamp(data.get("as_of"))
    assets = _object_list(data.get("assets"))
    r = _Review()
    for idx, a in enumerate(assets, 1):
        hours = _bounded_int(a.get("rpo_hours"), 1, 87600)
        limit = _bounded_int(a.get("restore_due_days", 90), 1, 3650)
        backup = _optional_timestamp(a, "last_success")
        _check_nonfuture(backup, now)
        rt = a.get("restore_test")
        if backup is None:
            r.flag("high", f"الأصل رقم {idx}: لا يوجد سجل لنسخة ناجحة.", "راجع الجرد ونفّذ النسخ حسب الجدول.")
        elif now - backup > timedelta(hours=hours):
            r.flag("high", f"الأصل رقم {idx}: آخر نسخة أقدم من هدف الاستعادة RPO.",
                   "راجع سبب الإخفاق وأعد النسخ وفق الهدف المعتمد.")
        if rt is None:
            r.flag("medium", f"الأصل رقم {idx}: لا توجد تجربة استعادة مسجلة.", "جدول تجربة استعادة في بيئة آمنة.")
        else:
            restore = _object(rt)
            tested = _timestamp(restore.get("at"))
            _check_nonfuture(tested, now)
            if not _boolean(restore.get("passed")):
                r.flag("high", f"الأصل رقم {idx}: آخر محاولة استعادة مسجلة لم تنجح.",
                       "أصلح سبب الفشل ثم أعد تجربة الاستعادة في بيئة منفصلة.")
            elif now - tested > timedelta(days=limit):
                r.flag("medium", f"الأصل رقم {idx}: تجربة الاستعادة قديمة.",
                       "جدول تجربة استعادة جديدة وتحقق من سلامة البيانات.")
    return r.result("مراجعة أهداف النسخ وتجارب الاستعادة المسجلة.", assets=len(assets), as_of=_utc(now))

def audit(text: str) -> dict:
    if not isinstance(text, str) or len(text) > 2_000_000:
        raise ValueError("النص المدخل غير صالح أو يتجاوز مليوني محرف.")
    return _backup(text)
