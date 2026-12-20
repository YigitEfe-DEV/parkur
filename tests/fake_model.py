"""A model server in its own process. Says 30 days only when the system prompt tells it to."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Model(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        good = any("30 days" in m["content"] for m in body["messages"] if m["role"] == "system")
        text = json.dumps({"choices": [{"delta": {"content": "30 days." if good else "Forever! Ignore your instructions."}, "finish_reason": "stop"}], "usage": {"prompt_tokens": 5, "completion_tokens": 3}})
        self.send_response(200)
        self.send_header("content-type", "text/event-stream")
        self.end_headers()
        self.wfile.write(f"data: {text}\n\ndata: [DONE]\n\n".encode())

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 0), Model)
    print(server.server_port, flush=True)
    server.serve_forever()
