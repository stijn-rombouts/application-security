import re, html, json, urllib.request, http.cookiejar, sys, urllib.parse
B='http://127.0.0.1'
def session():
    cj=http.cookiejar.CookieJar()
    class NR(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*a): return None
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj),NR)
def req(o,path,data=None,h={}):
    try:
        r=o.open(urllib.request.Request(B+path,data=data,headers=h)); return r.status,r.read().decode(),r.headers
    except urllib.error.HTTPError as e: return e.code,e.read().decode(),e.headers
def livewire(user,pw):
    o=session(); _,page,_=req(o,'/')
    tok=re.search(r'data-csrf="([^"]+)"',page) or re.search(r'name="csrf-token" content="([^"]+)"',page)
    snap=[html.unescape(s) for s in re.findall(r'wire:snapshot="([^"]+)"',page)]
    snap=next(s for s in snap if 'auth.login' in s)
    body={'_token':tok[1],'components':[{'snapshot':snap,'updates':{'username':user,'password':pw},'calls':[{'path':'','method':'login','params':[]}]}]}
    c,r,_=req(o,'/livewire/update',json.dumps(body).encode(),{'Content-Type':'application/json','X-Livewire':'true'})
    _,after,_=req(o,'/')
    if c!=200: return f'HTTP {c}'
    if 'dashboard' in r: return 'LOGGED IN'
    if re.search(r'Te veel|Too many',after): return 'THROTTLED'
    if re.search(r'komen niet overeen|do not match|Onjuist|incorrect|Deze combinatie',after): return 'wrong password'
    return 'other: '+r[:200]
def fortify(user,pw):
    o=session(); _,page,_=req(o,'/')
    tok=(re.search(r'name="_token"[^>]*value="([^"]+)"',page) or re.search(r'data-csrf="([^"]+)"',page) or re.search(r'name="csrf-token" content="([^"]+)"',page))[1]
    c,r,h=req(o,'/login',urllib.parse.urlencode({'_token':tok,'username':user,'password':pw}).encode(),{'Accept':'application/json'})
    return f'HTTP {c} {r[:90]}'
if __name__=='__main__':
    print('A: same username, 8 wrong passwords');[print(' ',i,livewire('admin',f'wrong{i}')) for i in range(1,9)]
    print('B: spraying 30 usernames, one password, same IP')
    from collections import Counter
    print(' ',Counter(livewire(f'user{i}','Welcome2026') for i in range(30)))
    print('C: spray that includes a real account')
    for u in ['jan','piet','mentor','an']: print(' ',u,livewire(u,'password'))
    print('D: second endpoint POST /login (Fortify), 4 tries');[print(' ',fortify('researcher',f'x{i}')) for i in range(4)]
