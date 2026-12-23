"""Read-only, loopback-only queue monitor. No files or model output served."""
from datetime import datetime
import fcntl
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer

import pi_repair as repair


LABELS = {"editing": "编辑", "checking": "复核", "exporting": "导出", "ready": "等待提交",
          "paused": "暂停", "blocked": "阻塞", "partial": "部分修复", "pushed": "已推送",
          "unchanged": "无需改动", "error": "错误跳过"}
ACTIVE = {"editing", "checking", "exporting", "ready"}


def timestamp(seconds):
    return datetime.fromtimestamp(seconds).strftime("%m-%d %H:%M:%S")


def live():
    path = repair.STATE / "controller.lock"
    if not path.exists():
        return False
    with path.open("r") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
        return False


def page():
    jobs = repair.queue()
    rows = repair.progress(jobs)
    stats = repair.summary(jobs, rows)
    state = repair.STATE / "session.json"
    session = repair.read(state) if state.exists() else {}
    running = session.get("state") == "running" and live()
    if running:
        status = "正在收尾" if stats["stop"] else "运行中"
    else:
        status = "本轮已结束" if not stats["remaining"] else "未运行"
    workers = {job["topic"]: job["worker"] for job in jobs}
    recent = sorted(rows.values(), key=lambda x: x["updated"], reverse=True)

    def table(title, records):
        result = f"<h2>{title} · {len(records)}</h2>"
        if not records:
            return result
        result += "<table><tr><th>分片</th><th>知识点</th><th>状态</th><th>更新时间</th></tr>"
        for rec in records:
            topic = rec["topic"]
            name = escape(repair.ROWS[topic]["title"])
            label = escape(LABELS.get(rec["state"], rec["state"]))
            result += (f'<tr><td>{workers[topic]}</td><td>{name}<br><small>{escape(topic)}</small></td>'
                       f'<td>{label}</td><td>{timestamp(rec["updated"])}</td></tr>')
        return result + "</table>"

    return ("""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="refresh" content="20"><title>数学笔记 · 修订进度</title>
<style>body{font:16px/1.6 system-ui;color:#183c39;background:#f8faf8;margin:4vh auto;
max-width:860px;padding:0 4%}h1{font-size:26px}h2{font-size:18px;margin:2em 0 .3em}
table{border-collapse:collapse;width:100%;text-align:left;font-size:14px}
td,th{padding:.6em .3em;border-bottom:1px solid #ceddd9}small{color:#546866}
progress{width:100%;accent-color:#167566}b{color:#006252}a{color:inherit}</style>
<a href="http://127.0.0.1:8000/">数学知识图书馆</a>"""
            + f"<h1>修订队列 · {status}</h1><b>已完成 {stats['complete']} / {stats['total']}</b>"
            + f"　待复核 {stats['needs_review']}　余下 {stats['remaining']}"
            + f"<progress value='{stats['complete']}' max='{stats['total']}'></progress>"
            + f"<small>已推送 {stats['states'].get('pushed', 0)}　无需改动 {stats['states'].get('unchanged', 0)}"
            + (". 错误跳过 " + str(stats['states'].get('error', 0)) if stats['states'].get('error') else "")
            + "　完成数不含待复核项。每 20 秒刷新，未代表出版审批。</small>"
            + ("<p>提交或推送正在等待确认。</p>" if stats["pending_push"] else "")
            + table("当前任务" if running else "上次未结束", [r for r in recent if r["state"] in ACTIVE])
            + table("最近处理", recent[:12])
            + table("需要复核", [r for r in recent if r["state"] in repair.HELD | {"paused"}])
            + "</html>")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        content = page().encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8001), Handler).serve_forever()
