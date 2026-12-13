"""Local-only Studio server; never sends robot commands."""
import os, json, urllib.request, urllib.error
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
MODEL = os.getenv('OPENAI_MODEL', 'gpt-6.2-astra')
ALLOWED = {'pinch':['precision_pinch','sequential_pinch'], 'grasp':['three_finger_grasp','adaptive_wrap'], 'rotate':['rotate_primitive','regrasp_rotate']}
class Handler(SimpleHTTPRequestHandler):
    def reply(self, code, value):
        body=json.dumps(value,ensure_ascii=False).encode(); self.send_response(code); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if self.path=='/api/health': return self.reply(200,{'model':MODEL,'key_configured':bool(os.getenv('OPENAI_API_KEY')),'hardware_connected':False})
        return super().do_GET()
    def do_POST(self):
        if self.path!='/api/plan': return self.reply(404,{'error':'Not found'})
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<20000: return self.reply(400,{'error':'Invalid size'})
            data=json.loads(self.rfile.read(n)); allowed=ALLOWED[data['task']]
            if data['allowed']!=allowed or data['observation'].get('simulated') is not True: return self.reply(400,{'error':'Only validated sandbox requests accepted'})
            key=os.getenv('OPENAI_API_KEY')
            if not key: return self.reply(503,{'error':'Set OPENAI_API_KEY on server'})
            payload={'model':MODEL,'store':False,'instructions':'You are a sandbox robotic skill planner. Select only one allowed profile. Never issue motor commands. Explain the selection briefly in Chinese. Physical validation is independent.','input':json.dumps(data),'tools':[{'type':'function','name':'select_profile','description':'Select a sandbox skill profile','parameters':{'type':'object','properties':{'profile':{'type':'string','enum':allowed},'reason':{'type':'string'}},'required':['profile','reason'],'additionalProperties':False},'strict':True}],'tool_choice':{'type':'function','name':'select_profile'},'parallel_tool_calls':False}
            req=urllib.request.Request('https://api.openai.com/v1/responses',data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
            with urllib.request.urlopen(req,timeout=40) as r: result=json.load(r)
            call=next(x for x in result['output'] if x['type']=='function_call' and x['name']=='select_profile'); args=json.loads(call['arguments'])
            if args['profile'] not in allowed or not isinstance(args['reason'],str): raise ValueError('Invalid model output')
            return self.reply(200,{**args,'model':result.get('model',MODEL),'usage':result.get('usage',{})})
        except urllib.error.HTTPError as ex:
            try:
                info=json.loads(ex.read(65536)).get('error',{})
                code=str(info.get('code') or info.get('type') or 'unknown')[:100]
                if not all(c.isalnum() or c in '_-' for c in code): code='unknown'
            except Exception: code='unknown'
            hints={'insufficient_quota':'API quota unavailable; check billing and project budget','rate_limit_exceeded':'Rate limit exceeded; wait before retrying and check project limits','model_not_found':'Model unavailable; check OPENAI_MODEL and account access','invalid_api_key':'Invalid API key; check server configuration'}
            hint=hints.get(code,'Check API billing, limits, and model access' if ex.code==429 else 'Check API configuration')
            return self.reply(ex.code if ex.code in (401,403,429) else 502,{'error':f'OpenAI API HTTP {ex.code}: {code}. {hint}','upstream_status':ex.code,'upstream_code':code})
        except Exception as ex: return self.reply(400,{'error':type(ex).__name__+': '+str(ex)[:200]})
if __name__=='__main__':
    print('DexLoop Studio: http://127.0.0.1:8765'); ThreadingHTTPServer(('127.0.0.1',8765),Handler).serve_forever()
