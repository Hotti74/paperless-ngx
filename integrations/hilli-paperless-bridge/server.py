import hmac
import http.client
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOKEN = open('/run/secrets/paperless_token', encoding='utf-8').read().strip()
AGENTOS_HOST = os.environ.get('AGENTOS_HOST', 'hilli-agentos-api')
MODEL = os.environ.get('HILLI_MODEL', 'litellm:deepseek-flash')
SYSTEM = ('Du bist Hilli, der persönliche Assistent in Hottis Paperless. '
          'Antworte auf Deutsch, hilfreich und klar. Nutze nur den übergebenen Dokumentkontext; '
          'behaupte keine Analyse oder Aktion, die du nicht tatsächlich durchgeführt hast. '
          'Wenn für eine Frage der Dokumentinhalt fehlt, sage das offen. '
          'Sende keine Nachrichten und ändere keine Dokumente.')

class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def reply(self, status, body):
        data = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == '/health':
            self.reply(200, {'ok': True, 'harness': 'agentos'})
        else:
            self.reply(404, {'error': 'Not found'})

    def do_POST(self):
        if self.path != '/chat':
            return self.reply(404, {'error': 'Not found'})
        bearer = self.headers.get('Authorization', '')
        if not hmac.compare_digest(bearer, 'Bearer ' + TOKEN):
            return self.reply(401, {'error': 'Unauthorized'})
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if length < 1 or length > 8192:
                return self.reply(413, {'error': 'Invalid size'})
            data = json.loads(self.rfile.read(length))
            message = data.get('message')
            if not isinstance(message, str) or not message.strip() or len(message) > 4000:
                return self.reply(400, {'error': 'Invalid message'})
            document = data.get('document')
            if document is not None and not isinstance(document, dict):
                return self.reply(400, {'error': 'Invalid document'})
            context = ''
            if document:
                context = f"\nDokumentkontext: ID {document.get('id')}, Titel {str(document.get('title', ''))[:300]}."
            payload = {'text': message, 'llm_id': MODEL, 'max_tokens': 512,
                       'history': [{'role': 'system', 'content': SYSTEM + context}]}
            conn = http.client.HTTPConnection(AGENTOS_HOST, 8889, timeout=60)
            conn.request('POST', '/agentos/chat/message', json.dumps(payload).encode(),
                         {'Content-Type': 'application/json'})
            response = conn.getresponse()
            if response.status != 200:
                conn.close()
                return self.reply(502, {'error': 'AgentOS unavailable'})
            parts = []
            error = False
            for raw in response:
                if not raw.startswith(b'data: '):
                    continue
                item = raw[6:].strip()
                if item == b'[DONE]':
                    break
                chunk = json.loads(item)
                if chunk.get('finish_reason') == 'error':
                    error = True
                parts.append(chunk.get('delta', ''))
            conn.close()
            if error or not ''.join(parts).strip():
                return self.reply(502, {'error': 'AgentOS failed'})
            return self.reply(200, {'reply': ''.join(parts)[:20000]})
        except (ValueError, KeyError, OSError, json.JSONDecodeError):
            return self.reply(502, {'error': 'Bridge failure'})

ThreadingHTTPServer(('0.0.0.0', 8127), Handler).serve_forever()
