"""1記事1ページの静的サイトを作る。使い方: python3 tools/build.py 元フォルダ 出力フォルダ"""
import json,re,sys,os,shutil,threading,functools,html
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
SRC,OUT=sys.argv[1:3];HOST='https://ronbun.shiokonbu.com'
# 専門家の確認、または論文本文の照合が済むまで公開しないもの
HOLD={'bloat','neuter-age','asteroid'};HOLD_FIELD={'medical'};HOLD_GUIDE={'bigdog'}
arts=[a for a in json.load(open(f'{SRC}/articles.json')) if a['id'] not in HOLD and a['field'] not in HOLD_FIELD]
s=open(f'{SRC}/index.html').read()
def r(x,y,n=1):
    global s
    assert s.count(x)==n,(s.count(x),x[:80]);s=s.replace(x,y)
shutil.rmtree(OUT,ignore_errors=True);os.makedirs(OUT)
i=s.index("const B=[[");j=s.index("const DY=");s=s[:i]+"const big=()=>'',wireBig=()=>{};\n"+s[j:]
r("medical:'医療',","")
s,n=re.subn(r'<a class="gcard" href="#g-bigdog">.*?</a>','',s);assert n==1
r("const h=location.hash.slice(1),","const h=document.body.dataset.r||'new',")
r("addEventListener('hashchange',view);","")
r("b.onclick=()=>location.hash=b.dataset.f","b.onclick=()=>location.href=P(b.dataset.f)")
r("location.hash=n.dataset.f;n.focus()","n.focus()")
r("fetch('articles.json')","fetch('/articles.json')")
r("A.find(x=>x.id==='plan')","A.find(x=>x.id==='plan')",s.count("A.find(x=>x.id==='plan')"))
r("const view=()=>{","const P=h=>h==='new'?'/':h.startsWith('a-')?`/a/${h.slice(2)}/`:h.startsWith('g-')?`/guide/${h.slice(2)}/`:h.startsWith('q-')?`/q/${h.slice(2)}/`:`/${h}/`;\nconst view=()=>{draw();document.querySelectorAll('a[href^=\"#\"]').forEach(a=>a.setAttribute('href',P(a.getAttribute('href').slice(1))))};\nconst draw=()=>{")
s=re.sub(r'<meta name="claude:search"[^>]*>\n?','',s)
r("この見本はAIが論文と資料を読んで作り、","記事はAIが論文と資料を読んで作り、")
os.makedirs(f'{OUT}/_t');open(f'{OUT}/articles.json','w').write(json.dumps(arts,ensure_ascii=False,separators=(',',':')))
F={'new':'最新','animals':'動物','ai':'AI','brain':'脳','mind':'心','econ':'経済','chem':'化学','space':'宇宙'}
path=lambda h:'/' if h=='new' else f'/a/{h[2:]}/' if h[:2]=='a-' else f'/guide/{h[2:]}/' if h[:2]=='g-' else f'/q/{h[2:]}/' if h[:2]=='q-' else f'/{h}/'
Q=dict(re.findall(r'"(\w[\w-]*)": \["([^"]+)", \[',s.split('const Q=')[1].split('\n')[0]))
pages=[(h,('つかう論文｜研究を、暮らしに使える形に' if h=='new' else f'{t}の研究｜つかう論文'),('世界の研究をわかりやすく紹介し、今日の使い方まで示す読みもの。出典と、どこまで信じてよいかも書いています。' if h=='new' else f'{t}の研究を、使い方と確かさつきで紹介します。')) for h,t in F.items()]
pages+=[(f'q-{k}',f'{t}ときに読む研究｜つかう論文' if not t.endswith(('う','り')) else f'「{t}」に効く研究の読みもの｜つかう論文',f'「{t}」という悩みに関わる研究を、使い方と確かさつきでまとめました。') for k,t in Q.items()]
pages+=[('g-switch','脳のスイッチを、自分で押す｜つかう論文','緊張、やる気、怒り、集中。いまの状態から、研究に基づく動かし方を選べます。5分の呼吸の案内つき。'),('g-motivation','やる気を動かす、7日間の練習｜つかう論文','やる気が出ないときの、1日10分の練習。始める前と後のやる気を記録し、自分に合う方法を探します。')]
pages+=[('a-'+a['id'],a['title']+'｜つかう論文',a['lead']) for a in arts]
ld={'a-'+a['id']:{'@context':'https://schema.org','@type':'Article','headline':a['title'],'description':a['lead'],'datePublished':a['date'],'inLanguage':'ja','mainEntityOfPage':HOST+path('a-'+a['id']),'publisher':{'@type':'Organization','name':'つかう論文'},'citation':{'@type':'ScholarlyArticle','name':a['source']['title'],'url':a['url']}} for a in arts}
h=functools.partial(SimpleHTTPRequestHandler,directory=OUT);h.log_message=lambda *a:None
class H(SimpleHTTPRequestHandler):
    def __init__(self,*a,**k):super().__init__(*a,directory=OUT,**k)
    def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{srv.server_port}'
def shell(k,t,d):
    e=html.escape;u=HOST+path(k);x=s.replace('<title>つかう論文</title>',f'<title>{e(t)}</title>\n<meta name="description" content="{e(d)}">\n<link rel="canonical" href="{u}">\n<meta property="og:title" content="{e(t)}"><meta property="og:description" content="{e(d)}"><meta property="og:url" content="{u}"><meta property="og:type" content="{"article" if k in ld else "website"}"><meta property="og:locale" content="ja_JP">'+(f'\n<script type="application/ld+json">{json.dumps(ld[k],ensure_ascii=False).replace("</","<"+chr(92)+"/")}</script>' if k in ld else ''))
    return x.replace('<body',f'<body data-r="{k}"',1)
assert s.count('<body')==1 and '<title>つかう論文</title>' in s
bad=[]
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':390,'height':844});g.on('pageerror',lambda e:bad.append(str(e)))
    g.route('**/*',lambda q:q.continue_() if '127.0.0.1' in q.request.url else q.abort())
    for k,t,d in pages:
        dst=OUT+path(k);os.makedirs(dst,exist_ok=True);x=shell(k,t,d);open(dst+'index.html','w').write(x)
        g.goto(base+path(k),wait_until='load');g.wait_for_function("document.querySelector('#post').innerHTML.length>50||document.querySelector('#list').children.length>0&&!document.querySelector('#list').textContent.includes('読み込んで')")
        if g.evaluate('document.documentElement.scrollWidth')!=390:bad.append('はみ出し '+k)
        L=g.evaluate("[...document.querySelectorAll('a[href^=\"/\"]')].map(a=>a.getAttribute('href'))")
        for l in set(L):
            if l not in {path(z[0]) for z in pages}:bad.append(f'切れたリンク {k} -> {l}')
        lst,post=g.evaluate("[document.querySelector('#list').innerHTML,document.querySelector('#post').innerHTML]")
        # 検索エンジンやAIがJSなしでも読めるよう、本文を書き込む
        x=re.sub(r'(<(\w+)[^>]*id="list"[^>]*>).*?(</\2>)',lambda m:m[1]+(lst if not post else '')+m[3],x,count=1,flags=re.S)
        if post:x=x.replace('<article id="post" hidden></article>','<article id="post">'+post+'</article>')
        open(dst+'index.html','w').write(x)
    b.close()
os.rmdir(f'{OUT}/_t')
open(f'{OUT}/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{HOST}{path(k)}</loc><lastmod>{max(a["date"] for a in arts)}</lastmod></url>\n' for k,_,_ in pages)+'</urlset>\n')
open(f'{OUT}/robots.txt','w').write(f'User-agent: *\nAllow: /\n\nSitemap: {HOST}/sitemap.xml\n')
open(f'{OUT}/CNAME','w').write('ronbun.shiokonbu.com\n');open(f'{OUT}/.nojekyll','w').close()
print(len(pages),'ページ',len(arts),'記事');print('\n'.join(sorted(set(bad))) or '問題なし')
