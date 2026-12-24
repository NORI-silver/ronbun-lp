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
r("const view=()=>{","const P=h=>h==='new'?'/':h.startsWith('a-')?`/a/${h.slice(2)}/`:h.startsWith('g-')?`/guide/${h.slice(2)}/`:h.startsWith('q-')?`/q/${h.slice(2)}/`:`/${h}/`;\nconst view=()=>{draw();document.querySelectorAll('a[href^=\"#\"]:not([data-j])').forEach(a=>a.setAttribute('href',P(a.getAttribute('href').slice(1))))};\nconst draw=()=>{")
s=re.sub(r'<meta name="claude:search"[^>]*>\n?','',s)
r("編集上判断しています。</p>","編集上判断しています。</p><p style=\"margin-top:12px\"><a href=\"/about/\">このサイトについて・アクセス解析</a></p>")
r("この見本はAIが論文と資料を読んで作り、","記事はAIが論文と資料を読んで作り、")
os.makedirs(f'{OUT}/_t');open(f'{OUT}/articles.json','w').write(json.dumps(arts,ensure_ascii=False,separators=(',',':')))
F={'new':'最新','animals':'動物','ai':'AI','brain':'脳','mind':'心','econ':'経済','chem':'化学','space':'宇宙'}
path=lambda h:'/' if h=='new' else f'/a/{h[2:]}/' if h[:2]=='a-' else f'/guide/{h[2:]}/' if h[:2]=='g-' else f'/q/{h[2:]}/' if h[:2]=='q-' else f'/{h}/'
Q=dict(re.findall(r'"(\w[\w-]*)": \["([^"]+)", \[',s.split('const Q=')[1].split('\n')[0]))
pages=[(h,('つかう論文｜研究を、暮らしに使える形に' if h=='new' else f'{t}の研究｜つかう論文'),('世界の研究をわかりやすく紹介し、今日の使い方まで示す読みもの。出典と、どこまで信じてよいかも書いています。' if h=='new' else f'{t}の研究を、使い方と確かさつきで紹介します。')) for h,t in F.items()]
pages+=[(f'q-{k}',f'{t}ときに読む研究｜つかう論文' if not t.endswith(('う','り')) else f'「{t}」に効く研究の読みもの｜つかう論文',f'「{t}」という悩みに関わる研究を、使い方と確かさつきでまとめました。') for k,t in Q.items()]
pages+=[('g-switch','脳のスイッチを、自分で押す｜つかう論文','緊張、やる気、怒り、集中。いまの状態から、研究に基づく動かし方を選べます。5分の呼吸の案内つき。'),('g-motivation','やる気を動かす、7日間の練習｜つかう論文','やる気が出ないときの、1日10分の練習。始める前と後のやる気を記録し、自分に合う方法を探します。')]
pages+=[('a-'+a['id'],a['title']+'｜つかう論文',a['lead']) for a in arts]
ld={'a-'+a['id']:{'@context':'https://schema.org','@type':'Article','headline':a['title'],'description':a['lead'],'datePublished':a['date'],'dateModified':a.get('updated',a['date']),'inLanguage':'ja','mainEntityOfPage':HOST+path('a-'+a['id']),'publisher':{'@type':'Organization','name':'つかう論文'},'citation':{'@type':'ScholarlyArticle','name':a['source']['title'],'url':a['url']}} for a in arts}
h=functools.partial(SimpleHTTPRequestHandler,directory=OUT);h.log_message=lambda *a:None
class H(SimpleHTTPRequestHandler):
    def __init__(self,*a,**k):super().__init__(*a,directory=OUT,**k)
    def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{srv.server_port}'
def shell(k,t,d):
    e=html.escape;u=HOST+path(k);x=s.replace('<title>つかう論文</title>',f'<title>{e(t)}</title>\n<meta name="description" content="{e(d)}">\n<link rel="canonical" href="{u}">\n<meta property="og:title" content="{e(t)}"><meta property="og:description" content="{e(d)}"><meta property="og:url" content="{u}"><meta property="og:type" content="{"article" if k in ld else "website"}"><meta property="og:locale" content="ja_JP">'+(f'\n<script type="application/ld+json">{json.dumps(ld[k],ensure_ascii=False).replace("</","<"+chr(92)+"/")}</script>' if k in ld else ''))
    return x.replace('<body',f'<body data-r="{k}"',1)
s=s.replace('<title>つかう論文</title>','<title>つかう論文</title>\n'+'<meta name="google-site-verification" content="MmM3OGz9LIPxBOmE4jR8GdP4vACP_FrchZwBLT3W0sM">\n<script src="/assets/ga.js" defer></script>',1)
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
            if l!='/about/' and l not in {path(z[0]) for z in pages}:bad.append(f'切れたリンク {k} -> {l}')
        lst,post=g.evaluate("[document.querySelector('#list').innerHTML,document.querySelector('#post').innerHTML]")
        # 検索エンジンやAIがJSなしでも読めるよう、本文を書き込む
        x=re.sub(r'(<(\w+)[^>]*id="list"[^>]*>).*?(</\2>)',lambda m:m[1]+(lst if not post else '')+m[3],x,count=1,flags=re.S)
        if post:x=x.replace('<article id="post" hidden></article>','<article id="post">'+post+'</article>')
        open(dst+'index.html','w').write(x)
    b.close()
os.makedirs(f'{OUT}/assets');open(f'{OUT}/assets/ga.js','w').write(open('/home/claude/ga.tpl.js').read().replace('__HOST__','ronbun.shiokonbu.com').replace('__TOOLS__','["bb","copy"]'))
css=re.search(r'<style>.*?</style>',s,re.S)[0];font=re.search(r'<link rel="stylesheet"[^>]*>',s)[0]
os.makedirs(f'{OUT}/about');open(f'{OUT}/about/index.html','w').write('<!DOCTYPE html>\n<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>このサイトについて｜つかう論文</title><meta name="description" content="つかう論文の運営、記事の作り方、アクセス解析について。"><link rel="canonical" href="'+HOST+'/about/">'+'<meta name="google-site-verification" content="MmM3OGz9LIPxBOmE4jR8GdP4vACP_FrchZwBLT3W0sM">\n<script src="/assets/ga.js" defer></script>'+font+css+'<style>.ab{max-width:680px;margin:0 auto;padding:28px 22px 60px}.ab h2{font-size:21px;margin:40px 0 10px}.ab p{margin:0 0 14px}.ab ul{padding-left:1.2em}</style></head><body><main class="ab"><p><a href="/">つかう論文のトップへ</a></p><h1>このサイトについて</h1><p style="margin-top:20px">世界の研究をわかりやすく紹介し、使い方まで示す読みものです。個人（SHIOKONBU）が運営しています。</p><h2>記事の作り方</h2><p>AIが論文や大学の発表を読んで書いています。どこまで読んで確かめたかは、各記事の「確認」に書いています。専門家の監修は、まだ受けていません。</p><p>研究の紹介であり、診断や治療の案内ではありません。体や心の不調は、医療機関に相談してください。</p><h2>誤りの連絡</h2><p><a href="https://github.com/NORI-silver/ronbun-lp/issues">GitHubの連絡ページ</a>からお知らせください。公開の場なので、個人情報は書かないでください。</p>'+'<h2>アクセス解析について</h2><p>サイトをよくするために、Google LLC（アメリカ）のアクセス解析を使っています。</p><ul><li><b>送られる情報</b>：見たページのURL、直前に見たページ、道具を使った回数、ブラウザや端末の種類、IPアドレス、クッキーなどのID</li><li><b>送られない情報</b>：入力した文字や、選んだ項目の中身</li><li><b>使う目的</b>：見られたページや回数を集計し、内容を直すため</li><li><b>止め方</b>：<a href="https://tools.google.com/dlpage/gaoptout?hl=ja">Googleの無効化アドオン</a>か、ブラウザのクッキー設定で止められます</li></ul>'+'</main></body></html>')
os.rmdir(f'{OUT}/_t')
open(f'{OUT}/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{HOST}{path(k)}</loc><lastmod>{max(a.get("updated",a["date"]) for a in arts)}</lastmod></url>\n' for k,_,_ in pages)+f'<url><loc>{HOST}/about/</loc></url>\n'+'</urlset>\n')
open(f'{OUT}/robots.txt','w').write(f'User-agent: *\nAllow: /\n\nSitemap: {HOST}/sitemap.xml\n')
open(f'{OUT}/CNAME','w').write('ronbun.shiokonbu.com\n');open(f'{OUT}/.nojekyll','w').close()
print(len(pages),'ページ',len(arts),'記事');print('\n'.join(sorted(set(bad))) or '問題なし')
