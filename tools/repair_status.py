"""Read-only loopback dashboard over the durable repair queue.

Serves only queue rows, ledger lines and captured phone screenshots from
``STATE/evidence``; no repository files, no model output, no writes.
"""
from datetime import datetime
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
import fcntl
import json
import re

import pi_repair as repair
import repair_queue as rq

LABELS = {"pending": "待处理", "claimed": "已领取", "editing": "编辑", "checking": "复核",
          "exporting": "导出", "ready": "等待提交", "committed": "已本地提交", "unchanged": "无需改动",
          "partial": "部分修复", "blocked": "阻塞", "error": "错误跳过", "paused": "暂停"}
ACTIVE = {"editing", "checking", "exporting", "ready", "claimed"}
SHOT = re.compile(r"^[A-Za-z0-9_-]+\.jpg$")


def timestamp(seconds):
    return datetime.fromtimestamp(int(seconds)).strftime("%m-%d %H:%M:%S") if seconds else "-"


def database():
    path = repair.queue_path()
    return rq.readonly(repair.STATE) if path.exists() else None


def summary_block(stats):
    rows = "".join(f"<tr><td>{escape(str(k))}</td><td>{v}</td></tr>"
                   for k, v in sorted(stats["states"].items()))
    tiers = "".join(f"<tr><td>{k} · {escape(rq.TIERS.get(k, ''))}</td><td>{v}</td></tr>"
                    for k, v in sorted(stats["tiers"].items()))
    return (f"<h2>总量</h2><table><tr><th>项</th><th>值</th></tr>"
            f"<tr><td>知识点</td><td>{stats['total']}</td></tr>"
            f"<tr><td>队列中可领取</td><td>{stats['queued']}</td></tr>"
            f"<tr><td>已收口（提交或无需改动）</td><td>{stats['complete']}</td></tr>"
            f"<tr><td>待人工复核</td><td>{stats['needs_review']}</td></tr>"
            f"<tr><td>轮次</td><td>{stats['campaign']}</td></tr>"
            f"<tr><td>重试过的知识点</td><td>{stats['retries']}</td></tr>"
            f"<tr><td>回收的过期租约</td><td>{stats['recovered']}</td></tr>"
            f"<tr><td>最近一小时完成</td><td>{stats['released_last_hour']}</td></tr>"
            f"<tr><td>当前占用</td><td>{stats['leased']}</td></tr></table>"
            f"<h2>状态</h2><table><tr><th>状态</th><th>数量</th></tr>{rows}</table>"
            f"<h2>优先级</h2><table><tr><th>档位</th><th>数量</th></tr>{tiers}</table>")


def topic_table(db, state=None, limit=120):
    rows = rq.rows(db)
    if state:
        rows = [r for r in rows if r["state"] == state]
    body = "".join(
        f"<tr><td><a href='/topic/{escape(r['topic'])}'>{escape(r['topic'])}</a></td>"
        f"<td>{r['tier']}</td><td>{escape(LABELS.get(r['state'], r['state']))}</td>"
        f"<td>{r['rounds']}/{r['attempts']}</td><td>{timestamp(r['updated'])}</td>"
        f"<td>{escape((r['reason'] or '')[:70])}</td></tr>" for r in rows[:limit])
    return ("<h2>知识点</h2><table><tr><th>ID</th><th>优先级</th><th>状态</th><th>轮次/尝试</th>"
            f"<th>更新时间</th><th>原因</th></tr>{body}</table>"
            f"<p>显示 {min(len(rows), limit)} / {len(rows)} 行。</p>")


def live(db):
    path = repair.STATE / "controller.lock"
    if not path.exists():
        return False
    with path.open("r") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
        return False


def ledger_table(db, limit=40):
    body = ""
    for row in rq.recent_ledger(db, limit):
        body += (f"<tr><td>{timestamp(row['ts'])}</td><td>{escape(row['kind'])}</td>"
                 f"<td>{escape(row['topic'] or '-')}</td><td>{escape(str(row['detail'] or '')[:120])}</td></tr>")
    return f"<h2>最近事件</h2><table><tr><th>时间</th><th>事件</th><th>知识点</th><th>详情</th></tr>{body}</table>"


def shots(root, topic):
    folder = root / "evidence" / topic
    if not folder.is_dir():
        return ""
    out = ""
    for label in ("before", "after"):
        part = folder / label
        if not part.is_dir():
            continue
        images = "".join(
            f"<figure><img src='/evidence/{escape(topic)}/{label}/{p.name}' width='150'>"
            f"<figcaption>{escape(p.name)}</figcaption></figure>"
            for p in sorted(part.iterdir()) if SHOT.match(p.name))
        out += f"<h3>{label}</h3><div class='shots'>{images}</div>"
    return out


def detail(db, topic):
    rows = [r for r in rq.rows(db) if r["topic"] == topic]
    if not rows:
        return None
    row = rows[0]
    evidence = {}
    for key in ("evidence", "issues"):
        if row.get(key):
            try:
                evidence[key] = json.loads(row[key])
            except ValueError:
                evidence[key] = row[key]
    events = "".join(
        f"<tr><td>{timestamp(r['ts'])}</td><td>{escape(r['kind'])}</td><td>{escape(str(r['detail'] or '')[:200])}</td></tr>"
        for r in db.execute("SELECT ts,kind,detail FROM ledger WHERE topic=? ORDER BY id DESC LIMIT 40", (topic,)))
    return (f"<h1>{escape(topic)}</h1><table>"
            f"<tr><th>状态</th><td>{escape(LABELS.get(row['state'], row['state']))}</td></tr>"
            f"<tr><th>优先级</th><td>{row['tier']}</td></tr>"
            f"<tr><th>本地提交</th><td>{escape(row['commit_sha'] or '-')}</td></tr>"
            f"<tr><th>轮次 / 尝试</th><td>{row['rounds']} / {row['attempts']}</td></tr>"
            f"<tr><th>原因</th><td>{escape(row['reason'] or '-')}</td></tr>"
            f"<tr><th>视觉验收</th><td>NOT_RUN（无视觉模型；截图为人工复核证据）</td></tr></table>"
            f"<h2>证据</h2><pre>{escape(json.dumps(evidence, ensure_ascii=False, indent=1)[:4000])}</pre>"
            f"{shots(repair.STATE, topic)}"
            f"<h2>事件</h2><table><tr><th>时间</th><th>事件</th><th>详情</th></tr>{events}</table>"
            f"<p><a href='/'>返回</a></p>")


def page(body, refresh=True):
    head = ('<meta http-equiv="refresh" content="20">' if refresh else "")
    return (f"<!doctype html><html lang='zh-CN'><meta charset='utf-8'>{head}"
            "<meta name='viewport' content='width=device-width,initial-scale=1'>"
            "<title>math-notes repair</title><style>"
            "body{font:14px/1.5 -apple-system,system-ui,sans-serif;margin:24px;max-width:1100px;color:#1b1b1b}"
            "table{border-collapse:collapse;margin:8px 0 20px}td,th{border-bottom:1px solid #ddd;"
            "padding:4px 10px;text-align:left;font-variant-numeric:tabular-nums}"
            "th{font-weight:600;color:#555}h1{font-size:20px}h2{font-size:16px;margin-top:24px}"
            ".shots{display:flex;flex-wrap:wrap;gap:10px}figure{margin:0}figcaption{font-size:11px;color:#666}"
            "pre{background:#f6f6f6;padding:12px;overflow:auto;font-size:12px}"
            "a{color:#12459b}</style><body>" + body + "</body></html>")


def render(db, state=None, topic=None):
    if db is None:
        return page("<h1>队列尚未创建</h1><p>运行 <code>tools/repair_background.sh start</code> 后生成。</p>",
                    refresh=False)
    if topic:
        body = detail(db, topic)
        if body is None:
            return page("<h1>未知知识点</h1>", refresh=False)
        return page(body, refresh=False)
    stats = rq.stats(db)
    session = repair.STATE / "session.json"
    label = "运行中" if live(db) else "未运行"
    if session.exists():
        info = repair.read(session)
        label = (f"{label} · session={info.get('state')} · pid {info.get('pid')}"
                 f" · 启动 {timestamp(info.get('started'))}")
    body = (f"<h1>math-notes 逐篇修订队列</h1><p>控制器：{escape(label)}"
            f"{' · STOP 已置位' if (repair.STATE / 'STOP').exists() else ''}</p>"
            + summary_block(stats) + topic_table(db, state) + ledger_table(db))
    return page(body)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        return

    def send(self, code, body, kind="text/html; charset=utf-8"):
        raw = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path = self.path.split("?")[0]
        query = dict(part.split("=", 1) for part in self.path.partition("?")[2].split("&") if "=" in part)
        db = database()
        if path.startswith("/evidence/"):
            parts = path[len("/evidence/"):].split("/")
            if len(parts) != 3 or not SHOT.match(parts[2]) or not re.fullmatch(r"[A-Za-z0-9_-]+", parts[0]):
                return self.send(400, "bad path", "text/plain")
            if parts[1] not in ("before", "after"):
                return self.send(400, "bad label", "text/plain")
            target = (repair.STATE / "evidence" / parts[0] / parts[1] / parts[2]).resolve()
            root = (repair.STATE / "evidence").resolve()
            if not target.is_relative_to(root) or not target.is_file() or target.is_symlink():
                return self.send(404, "missing", "text/plain")
            return self.send(200, target.read_bytes(), "image/jpeg")
        if path.startswith("/topic/"):
            return self.send(200, render(db, topic=path[len("/topic/"):]))
        return self.send(200, render(db, state=query.get("state")))


def main():
    server = HTTPServer(("127.0.0.1", 8001), Handler)
    print("dashboard http://127.0.0.1:8001/", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
