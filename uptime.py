"""Refresh a single public reading. Run periodically in a dedicated cache directory."""
import json
import time
from http.client import HTTPSConnection
from pathlib import Path
from tempfile import NamedTemporaryFile


def reading():
    connection = HTTPSConnection("status.phronema.xyz", timeout=5)
    try:
        connection.request("GET", "/api/services/17")
        response = connection.getresponse()
        if response.status != 200 or response.headers.get_content_type() != "application/json":
            raise ValueError("Statping unavailable")
        data = response.read(8193)
        if len(data) > 8192:
            raise ValueError("Oversized status response")
        monitor = json.loads(data)
    finally:
        connection.close()
    if not isinstance(monitor, dict):
        raise ValueError("Invalid Statping response")
    value = monitor.get("online_7_days")
    if (monitor.get("id") != 17 or monitor.get("public") is not True
            or type(value) not in (int, float) or not 0 <= value <= 100):
        raise ValueError("Invalid public uptime")
    return {"percent": round(value, 2), "updated": int(time.time())}


if __name__ == "__main__":
    result = reading()
    with NamedTemporaryFile(mode="w", dir=".", delete=False) as f:
        json.dump(result, f)
    temp = Path(f.name)
    temp.chmod(0o644)
    temp.replace("uptime.json")
