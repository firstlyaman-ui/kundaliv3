"""Mobile form/persistence regression (synthetic browser payload; API separately tested).
A local TestClient-backed HTTP server serves the real UI; no production traffic or payments.
Set KV3_CHROMIUM to the path of a Chromium executable if Playwright's browser is absent.
"""
import os, sys, tempfile, secrets, socket, subprocess, time
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
env=os.environ.copy();env.update(PYTHONPATH=str(root),PAYMENT_MODE='demo',UNLOCK_TOKEN_SECRET=secrets.token_hex(24),KV3_LOCAL_STORE=tempfile.mkdtemp());env.pop('BLOB_READ_WRITE_TOKEN',None)
s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close()
origin=f'http://127.0.0.1:{port}'
import threading, http.server
sys.path.insert(0,str(root));os.environ.update(env)
import app
from fastapi.testclient import TestClient
client=TestClient(app.app)
class Handler(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  r=client.get(self.path)
  self.send_response(r.status_code)
  for k,v in r.headers.items():
   if k.lower() not in ('content-length','content-encoding','transfer-encoding','connection'): self.send_header(k,v)
  self.send_header('Content-Length',str(len(r.content)));self.end_headers();self.wfile.write(r.content)
 def do_POST(self):
  r=client.post(self.path,content=self.rfile.read(int(self.headers.get('content-length','0'))),headers={'content-type':self.headers.get('content-type','application/json')})
  self.send_response(r.status_code);self.send_header('Content-Type',r.headers.get('content-type','application/json'));self.send_header('Content-Length',str(len(r.content)));self.end_headers();self.wfile.write(r.content)
 def log_message(self,*args): pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',port),Handler)
thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
try:
 with sync_playwright() as pw:
  executable=os.environ.get('KV3_CHROMIUM') or ('/tmp/chromium' if Path('/tmp/chromium').is_file() else None)
  browser=pw.chromium.launch(**({'executable_path':executable} if executable else {}),args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
  context=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
  page=context.new_page()
  errors=[];requests=[]
  page.on('pageerror',lambda err:errors.append(str(err)))
  def capture(route):
   requests.append(route.request.post_data_json)
   route.fulfill(status=200,content_type='text/html',headers={'X-KV3-Access':'preview','X-KV3-Have':'none'},body='<html><head></head><body><p>Test report only.</p></body></html>')
  page.route('**/api/report',capture)
  page.goto(origin+'/',wait_until='domcontentloaded')
  assert page.locator('#maritalBox').is_hidden()
  page.fill('#date','1993-01-01')
  assert page.locator('#maritalBox').is_visible()
  assert page.locator('#marital_status').input_value()=='unspecified'
  assert page.locator('#marital_status').get_attribute('aria-describedby')=='maritalHint'
  assert page.locator('#marital_status option').count()==6
  page.locator('[data-seg=ver] button[data-v=v8]').click()
  assert page.locator('#partnerSwitch').is_hidden()
  page.locator('[data-seg=ver] button[data-v=v6]').click()
  assert page.locator('#partnerSwitch').is_visible()
  page.select_option('#marital_status','married')
  page.fill('#date','2020-01-01')
  assert page.locator('#maritalBox').is_hidden() and page.locator('#marital_status').input_value()=='unspecified'
  assert page.locator('#partnerSwitch').is_hidden()
  page.fill('#date','1993-01-01')
  assert page.locator('#marital_status').input_value()=='unspecified'
  page.select_option('#marital_status','separated')
  page.fill('#name','Fictional Person');page.fill('#time','10:30')
  page.locator('#manual').evaluate('e=>e.hidden=false')
  page.fill('#lat','26.8467');page.fill('#lon','80.9462');page.fill('#tz','Asia/Kolkata');page.fill('#place','Lucknow')
  page.check('#savelocal')
  page.click('#go')
  page.wait_for_selector('#sheet.on')
  assert requests[-1]['marital_status']=='separated'
  assert page.evaluate("JSON.parse(localStorage.getItem('kv3_saved_profiles')).profiles[0].marital_status")=='separated'
  body=requests[-1]
  page.click('#close')
  page.reload(wait_until='domcontentloaded')
  page.click('#saveduse')
  assert page.locator('#marital_status').input_value()=='separated'
  page.evaluate("""b=>localStorage.setItem('kv3_paid',JSON.stringify([{k:'synthetic',label:'Test',ver:'v6',lang:'en',b}]))""",body)
  page.reload(wait_until='domcontentloaded')
  page.click('#unlockslist button')
  page.wait_for_selector('#sheet.on')
  assert requests[-1]['marital_status']=='separated'
  assert not errors,errors
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  browser.close()
  print('PASS mobile optional status, age gate, default, POST, saved-profile restore, purchased-report reopen, no overflow or JS errors')
finally:
 server.shutdown();server.server_close()
