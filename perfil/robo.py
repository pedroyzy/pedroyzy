"""Robô do perfil: lê os cliques dos visitantes (issues "xp:python", "pet:carinho"...), atualiza o estado e responde.

    python perfil/robo.py aplicar      soma o XP, muda o humor da Mel e redesenha tudo
    python perfil/robo.py responder    depois do commit: comenta e fecha cada issue
"""
import json, os, re, sys, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).parent))
import gerar
from textos import FERRAMENTAS, XP_POR_CLIQUE

DESCANSO = timedelta(minutes=10)                            # um clique de cada tipo por pessoa a cada 10 minutos
HUMOR_DURA = timedelta(hours=1)
HUMORES = {'carinho': 'A Mel adorou o carinho! Vai ficar feliz no perfil por uma hora.', 'petisco': 'Sumiu em uma mordida! A Mel vai comer no perfil por uma hora.'}
TITULO = re.compile(r'(xp|pet):([a-z]{1,20})')
RESPOSTAS = Path(os.environ.get('RUNNER_TEMP', tempfile.gettempdir())) / 'respostas-perfil.json'


def api(caminho, dados=None, metodo=None):
    r = Request(f'https://api.github.com/repos/{os.environ["GITHUB_REPOSITORY"]}/{caminho}', method=metodo,
                data=json.dumps(dados).encode() if dados is not None else None,
                headers={'Authorization': f'Bearer {os.environ["GITHUB_TOKEN"]}', 'Accept': 'application/vnd.github+json', 'User-Agent': 'robo-do-perfil'})
    with urlopen(r, timeout=30) as resposta:
        return json.load(resposta)


def entender(titulo):
    """O título vem de qualquer pessoa: só vale se for exatamente uma ação conhecida."""
    m = TITULO.fullmatch(titulo.strip().lower())
    if m and (m[2] in FERRAMENTAS if m[1] == 'xp' else m[2] in HUMORES):
        return m[1], m[2]
    return None


def data(issue):
    return datetime.fromisoformat(issue['created_at'].replace('Z', '+00:00'))


def cansado(issue, tipo, anteriores):
    """Já houve outro clique do mesmo tipo, da mesma pessoa, nos 10 minutos antes deste?"""
    return any(o['number'] != issue['number'] and o['title'].strip().lower().startswith(tipo + ':')
               and timedelta(0) <= data(issue) - data(o) < DESCANSO for o in anteriores)


def aplicar(issues, estado, agora, buscar):
    """Aplica os cliques em ordem. Devolve as respostas de cada issue."""
    respostas = {}
    for i in sorted(issues, key=lambda i: i['number']):
        if 'pull_request' in i or not TITULO.fullmatch(i['title'].strip().lower()):
            continue                                       # issue comum: o robô não mexe
        acao = entender(i['title'])
        if not acao:
            respostas[i['number']] = 'Não conheço essa ação. Use um dos ícones do perfil.'
            continue
        tipo, valor = acao
        if cansado(i, tipo, buscar(i)):
            respostas[i['number']] = 'Calma, você acabou de passar por aqui! Tente de novo em 10 minutos.'
        elif tipo == 'xp':
            estado['xp'][valor] += XP_POR_CLIQUE
            respostas[i['number']] = f'Valeu! +{XP_POR_CLIQUE} XP de **{FERRAMENTAS[valor]}** para o Pedro (agora são {estado["xp"][valor]}). O perfil já foi atualizado.'
        else:
            estado['humor'], estado['ate'] = valor, (agora + HUMOR_DURA).isoformat(timespec='seconds')
            respostas[i['number']] = HUMORES[valor] + ' De madrugada ela só aparece dormindo.'
    return respostas


def main(modo):
    if modo == 'aplicar':
        agora, estado = datetime.now(timezone.utc), gerar.ler_estado()
        buscar = lambda i: api('issues?' + urlencode({'state': 'all', 'creator': i['user']['login'], 'per_page': 30}))
        respostas = aplicar(api('issues?state=open&per_page=100'), estado, agora, buscar)
        if respostas:
            gerar.ESTADO.write_text(json.dumps(estado, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
        RESPOSTAS.write_text(json.dumps(respostas), encoding='utf-8')
        print(len(respostas), 'clique(s);', gerar.gerar(agora))
    elif modo == 'responder':
        for numero, texto in json.loads(RESPOSTAS.read_text(encoding='utf-8')).items():
            api(f'issues/{int(numero)}/comments', {'body': texto})
            api(f'issues/{int(numero)}', {'state': 'closed'}, 'PATCH')
    else:
        sys.exit('use: robo.py aplicar | responder')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '')
