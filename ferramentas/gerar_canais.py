"""Gera assets/v2/dados-fisica.js e dados-online.js a partir de assets/v2/dados.js.
Cada arquivo leva só os preços do seu canal: quem abre o link /fisica/ não recebe os preços online, e vice-versa.
Rodar sempre que dados.js mudar:  python3 ferramentas/gerar_canais.py"""
import json,subprocess,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F=json.loads(subprocess.run(['node','-e',f"global.window={{}};require('{R}/assets/v2/dados.js');console.log(JSON.stringify(window.FX_CAT))"],capture_output=True,text=True).stdout)
for canal,(c,v) in {'fisica':('fc','fv'),'online':('oc','ov')}.items():
    itens=[]
    for i in F['itens']:
        if i.get(c) is None: continue          # item que não é vendido neste canal nem entra no arquivo
        j={k:i[k] for k in ('l','m','b','sku','skuCat','ean','lb')}
        j['fc'],j['fv'],j['oc'],j['ov']=(i['fc'],i['fv'],None,None) if canal=='fisica' else (None,None,i['oc'],i['ov'])
        itens.append(j)
    out={'canal':canal,'itens':itens,'padrao':F['padrao'],'foraDeEstoque':F.get('foraDeEstoque',[]),'emEstoque':F.get('emEstoque',[]),'codigos':F.get('codigos',[])}
    open(f'{R}/assets/v2/dados-{canal}.js','w',encoding='utf-8').write(
        f'/* GERADO por ferramentas/gerar_canais.py a partir de dados.js. Não editar à mão. Só preços da loja {"física" if canal=="fisica" else "online"}. */\n'
        'window.FX_CAT = '+json.dumps(out,ensure_ascii=False)+';\n')
    print(canal,len(itens),'itens')

# ---------- páginas do catálogo travadas por canal: /fisica/ e /online/ ----------
import hashlib,re
ver=lambda f: hashlib.sha1(open(f'{R}/assets/v2/{f}','rb').read()).hexdigest()[:10]
base=open(f'{R}/index.html',encoding='utf-8').read()
base=re.sub(r'assets/v2/dados\.js\?v=[0-9a-z]+',f'assets/v2/dados.js?v={ver("dados.js")}',base)
for f in ('index.html','404.html'): open(f'{R}/{f}','w',encoding='utf-8').write(base)
for canal,c,nome in (('fisica','f','Loja física'),('online','o','Loja online')):
    h=base
    rep=[('"assets/v2/','"../assets/v2/'),('src="fx-disponibilidade.js','src="../fx-disponibilidade.js'),
         ('href="favicon.ico','href="../favicon.ico'),('href="favicon-32.png','href="../favicon-32.png'),('href="apple-touch-icon.png','href="../apple-touch-icon.png'),
         ('<button type="button" id="trocar">Trocar canal</button>',''),
         ("document.getElementById('trocar').addEventListener('click',perguntar);",''),
         ("try{history.replaceState(null,'','#'+(c==='f'?'fisica':'online'))}catch(e){}",''),
         ("const h0=location.hash.slice(1); if(h0==='fisica')escolher('f'); else if(h0==='online')escolher('o'); else perguntar();",f"escolher('{c}');"),
         ("addEventListener('hashchange',()=>{const h=location.hash.slice(1);if(h==='fisica'&&C!=='f')escolher('f');else if(h==='online'&&C!=='o')escolher('o')});",'')]
    for a,z in rep:
        assert a in h,(canal,a); h=h.replace(a,z)
    h=re.sub(r'\.\./assets/v2/dados\.js\?v=[0-9a-z]+',f'../assets/v2/dados-{canal}.js?v={ver(f"dados-{canal}.js")}',h)
    h=h.replace('href="https://edeerickson.github.io/Catalogo/"',f'href="https://edeerickson.github.io/Catalogo/{canal}/"')
    h=re.sub(r'(property="og:url" content=")https://edeerickson\.github\.io/Catalogo/(")',rf'\1https://edeerickson.github.io/Catalogo/{canal}/\2',h)
    h=h.replace('<title>FISHERMANS — Catálogo Interativo para Lojistas</title>',f'<title>FISHERMANS — Catálogo Interativo para Lojistas · {nome}</title>')
    os.makedirs(f'{R}/{canal}',exist_ok=True); open(f'{R}/{canal}/index.html','w',encoding='utf-8').write(h)
    print('página',canal,'ok')
