import json, os, sys, time, winsound
import pyaudio, pyttsx3, pywhatkit, requests
import tkinter as tk
from tkinter import messagebox
from datetime import datetime
from random import choice
from vosk import Model, KaldiRecognizer

CIDADE = 'São Paulo'
OLA = ['Olá, tudo bem?', 'Oi', 'Hello']
COMO_ESTOU = ['Estou bem, obrigada por perguntar.', 'Bem', 'Estou bem', 'Me sinto bem']
HISTORIA = 'Oi, sobre a minha história, iniciou-se por um incrível grupo de estudantes do terceiro ano do ensino médio que decidiram me criar, pois tinham que realizar um trabalho de conclusão do curso técnico. E assim, com carinho e um pouco de stress, nasci para ajudá-los em seus afazeres.'
RECICLAGEM = 'Lembre-se das lixeiras seletivas e suas cores, pois são grandes aliadas do meio ambiente. Suas cores são: Azul - papel e papelão. Vermelha - plástico. Verde - vidro. Amarela - metal. Com isso, o trabalho dos catadores é facilitado e os resíduos chegam ao destino apropriado mais rápido.'
PIADAS = [
    'Sabe o que é um bis na água? Uma bisnaguinha',
    'Eu tomo café. A Cláudia, leite. Eu tomo gelado. O Clark, Kent.',
    'Eu morava numa ilha e me mudei para outra. Isso não foi um trocadilho, mas uma trocadilha',
    'Por que o jacaré tirou o filho da escola? Porque ele réptil de ano!',
    'Qual é o animal que não vale mais nada? O javali!',
    'Sabe o que o melão estava fazendo de mãos dadas com o mamão perto de Copacabana? Levando o mamão papaya.',
    'Tinha dois caminhões voando. Um deles caiu. Por que o outro continuou voando? Porque era caminhão-pipa.',
    'Sabe o que acontece com a Inglaterra quando chove? Vira InglaLama',
    'Não sou palhaço para contar piada']

def clima():
    return requests.get('https://api.openweathermap.org/data/2.5/weather', timeout=10, params={
        'q': CIDADE, 'units': 'metric', 'appid': os.environ['OPENWEATHER_KEY']}).json()

def temperatura():
    m = clima()['main']
    return f"A temperatura de agora é {m['temp']:.2f}º. Hoje temos uma máxima de {m['temp_max']:.2f}º e uma mínima de {m['temp_min']:.2f}º"

def info_cidade():
    c = clima()
    return f"Mostrando informações de {CIDADE}. Umidade: {c['main']['humidity']}%. Nebulosidade: {c['clouds']['all']}%. Velocidade do vento: {c['wind']['speed']} m/s. Direção do vento: {c['wind']['deg']} graus"

def executar(titulo, texto, acao=None):
    janela = tk.Tk()
    janela.geometry('840x480')
    frames = [tk.PhotoImage(file='interface.gif', format=f'gif -index {i}') for i in range(2)]
    label = tk.Label(janela)
    label.pack(ipadx=150, ipady=150)
    def animar(i=0):
        label.configure(image=frames[i])
        janela.after(1000, animar, 1 - i)
    animar()
    messagebox.showinfo('Executando', f'Comando {titulo}')
    print(texto)
    engine.say(texto)
    engine.runAndWait()
    if acao: acao()
    janela.after(3500, janela.destroy)
    janela.mainloop()

# (título, frases aceitas, resposta, programa a abrir)
COMANDOS = [
    ('de horário', ['eva que horas são', 'eva me diga as horas', 'eva que oração', 'me diga as horas', 'eva me siga as horas'], lambda: f'{datetime.now():São %H horas e %M minutos}', None),
    ('de data', ['eva qual a data de hoje', 'a data de hoje', 'é com a data de hoje', 'eva com a data de hoje', 'da qual a data de hoje', 'qual a data de hoje', 'com a data de hoje', 'eva qual o dia de hoje', 'o eva com a data de hoje', 'eva a data de hoje', 'que dia é hoje', 'qual o dia de hoje', 'ela com a data de hoje'], lambda: f'{datetime.now():Hoje é dia %d do mês %m}', None),
    ('de olá', ['olá eva', 'ou a eva', 'oi eva'], lambda: choice(OLA), None),
    ('de tudo bem', ['tudo bem eva', 'como você está eva', 'tudo bem', 'como você'], lambda: choice(COMO_ESTOU), None),
    ('sobre reciclagem', ['eva como reciclar', 'eva explique sobre reciclagem', 'como reciclar', 'explique sobre reciclagem', 'clique sobre reciclagem', 'eva e clique sobre a reciclagem', 'clique sobre a reciclagem'], lambda: RECICLAGEM, None),
    ('de informações da cidade', ['eva mostre as informações da cidade', 'eva mostra as informações da cidade', 'mostra as informações da cidade'], info_cidade, None),
    ('de temperatura', ['eva qual a temperatura', 'eva com a temperatura', 'eva cota pirata', 'pacote temperatura', 'é com a temperatura'], temperatura, None),
    ('de piada', ['eva com uma piada', 'eva conte uma piada'], lambda: choice(PIADAS), None),
    ('da história da Eva', ['conte sobre você', 'conte sua história', 'conte sua história eva', 'com sobre você', 'cote sobre você', 'contei sobre você', 'conto sobre você'], lambda: HISTORIA, None),
    ('para abrir explorador de arquivos', ['abrir explorador de arquivos', 'abra explorador de arquivos', 'abra a história de arquivos', 'abrir arquivos', 'abrir e explorador de arquivos'], lambda: 'Abrindo explorador de arquivos', 'explorer.exe'),
    ('para abrir Spotify', ['abrir spotify', 'abra spotify', 'abrir esportes', 'abra esportes'], lambda: 'Abrindo Spotify', 'spotify.exe'),
    ('para abrir o Google', ['abrir google', 'abra google'], lambda: 'Abrindo Google', 'chrome.exe'),
    ('para abrir o bloco de notas', ['abrir bloco de notas', 'abra bloco de notas'], lambda: 'Abrindo bloco de notas', 'notepad.exe')]
DESLIGAR = ['eva desligar', 'desligar', 'eva de gaia', 'eva deve ligar', 'erva desligar', 'eva desliga', 'desligar eva', 'desliga eva']

engine = pyttsx3.init()
winsound.PlaySound('eva boot.wav', winsound.SND_ASYNC)
rec = KaldiRecognizer(Model('model'), 16000)
stream = pyaudio.PyAudio().open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=2048)

while True:
    if not rec.AcceptWaveform(stream.read(2048, exception_on_overflow=False)): continue
    fala = json.loads(rec.Result())['text']
    print('Você disse:', fala)
    if fala in DESLIGAR:
        winsound.PlaySound('exit to eva.wav', winsound.SND_ASYNC)
        time.sleep(1)
        sys.exit()
    elif 'toque' in fala:
        busca = fala.replace('toque', '').strip()
        executar('do YouTube', f'Tocando {busca}', lambda: pywhatkit.playonyt(busca))
    elif 'pesquisa' in fala:
        busca = fala.replace('pesquisa', '').strip()
        executar('de pesquisa', f'Pesquisando {busca}', lambda: pywhatkit.search(busca))
    else:
        for titulo, frases, resposta, programa in COMANDOS:
            if fala in frases or (resposta is info_cidade and frases[0] in fala):
                try: texto = resposta()
                except (KeyError, requests.RequestException): texto = 'Não consegui consultar o clima. Confira a internet e a chave OPENWEATHER_KEY.'
                executar(titulo, texto, (lambda: os.startfile(programa)) if programa else None)
                break
