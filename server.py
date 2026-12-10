from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
import json,re,os
from youtube_transcript_api import YouTubeTranscriptApi
os.chdir(os.path.dirname(os.path.abspath(__file__)))
class Handler(SimpleHTTPRequestHandler):
 def do_GET(self):
  u=urlparse(self.path)
  if u.path!='/api/captions': return super().do_GET()
  try:
   v=parse_qs(u.query).get('id',[''])[0]
   if not re.fullmatch(r'[\w-]{11}',v): raise ValueError('Invalid video ID')
   tr=YouTubeTranscriptApi().list(v).find_transcript(['en','en-US','en-GB'])
   en=tr.fetch(); th=[]
   try: th=list(tr.translate('th').fetch())
   except Exception: pass
   result={'items':[{'start':a.start,'end':a.start+a.duration,'en':a.text,'th':next((b.text for b in th if abs(b.start-a.start)<0.5),'')} for a in en]}; code=200
  except Exception as e: result={'error':str(e)}; code=502
  self.send_response(code); self.send_header('Content-Type','application/json; charset=utf-8'); self.end_headers(); self.wfile.write(json.dumps(result,ensure_ascii=False).encode())
ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT','8765'))),Handler).serve_forever()
