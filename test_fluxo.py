"""Teste local isolado, sem dados reais."""
import tempfile, os, subprocess, socket, sys, urllib.request, urllib.error, http.cookiejar, json, time
with tempfile.TemporaryDirectory() as d:
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0)); port=sock.getsockname()[1]
    env={**os.environ,'LAGOA_DB':d+'/test.sqlite3','LAGOA_MANAGER_PASSWORD':'teste-local-987654','LAGOA_MANAGER_USER':'gestor','LAGOA_SECURE_COOKIE':'0','DATABASE_URL':''}; env.pop('RENDER',None)
    for key in list(env):
        if key.startswith('LAGOA_BOOTSTRAP_ADMIN_'): env.pop(key)
    p=subprocess.Popen([sys.executable,'server.py','--host','127.0.0.1','--port',str(port)],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    base=f'http://127.0.0.1:{port}'
    def client(): return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    def call(c,path,data=None,status=200):
        req=urllib.request.Request(base+path,data=json.dumps(data).encode() if data is not None else None,headers={'Content-Type':'application/json'})
        try: r=c.open(req,timeout=5)
        except urllib.error.HTTPError as e: r=e
        assert r.code==status,(path,r.code,status,r.read())
        return json.load(r)
    try:
        for _ in range(60):
            try: call(client(),'/health'); break
            except (OSError,urllib.error.URLError): time.sleep(.1)
        m=client(); o=client(); s=client()
        call(m,'/api/login',{'username':'gestor','password':'teste-local-987654'}); assert len(call(m,'/api/users'))==1
        for username,role in [('operador','operator'),('supervisora','supervisor')]: call(m,'/api/users',{'name':username,'username':username,'password':'teste-local-987654','role':role,'team':'SDR'},201)
        for c,u in [(o,'operador'),(s,'supervisora')]: call(c,'/api/login',{'username':u,'password':'teste-local-987654'})
        data={'subject':'Teste','type':'Outro','description':'Motivo teste','link':'','priority':'Normal'}
        call(o,'/api/requests',data,400); data['other_type']='Especificado'; r=call(o,'/api/requests',data,201); assert r['ticket']=='LAG-0000001'
        call(o,'/api/users',status=403); decision={'status':'approved','reason':'Autorizado no teste'}; path=f"/api/requests/{r['id']}/decision"
        call(o,path,decision,403); call(m,path,decision); call(s,path,decision,409)
        result=call(o,'/api/requests')[0]; assert result['decided_at'] and result['duration_seconds']>=0 and result['status']=='approved'
        r2=call(m,'/api/requests',data,201); call(s,f"/api/requests/{r2['id']}/decision",{'status':'denied','reason':'Teste'}); assert len(call(o,'/api/requests'))==1 and len(call(m,'/api/requests'))==2
        print('PASS: gestor único, usuários, Outro obrigatório, ticket, permissões, decisão, tempo, isolamento e dupla decisão.')
    finally: p.terminate(); p.wait()
