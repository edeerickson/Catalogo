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
