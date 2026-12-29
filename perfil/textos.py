"""Tudo o que está escrito no perfil. Para mudar um texto, mexa só aqui e rode: python perfil/gerar.py"""

# Conhecimentos: nome no link e nome que aparece. Para incluir outro, acrescente aqui e copie um ícone no README.
FERRAMENTAS = {'python': 'Python', 'java': 'Java', 'html': 'HTML'}

IDADE = 21                                 # o nível do cartão é a idade: mude no aniversário
IDADE_MEL = 7                              # idem, para a Mel
XP_POR_CLIQUE = 10
XP_POR_META = 100                          # a barra enche de 100 em 100
DORME, ACORDA = 1, 8                       # horas, no horário do Recife

TEXTOS = {
    'pt': {
        'idioma': 'EN', 'idioma_alt': 'Read in English',
        'dona': 'Mel',
        'oi': ['Psst! Esse é o meu humano.', 'Ele faz os jogos, eu faço a segurança.'],
        'oi_noite': ['Shh! Ele dormiu no teclado.', 'Eu fico de guarda. Mais ou menos.'],
        'cargo': 'DESIGNER E FRONTEND DEV',
        'resumo': ['Estudante de ADS, apaixonado por', 'criar software e jogos.'],
        'acordado': 'Online · criando algo novo', 'dormindo': 'Dormindo · volto às 8h',
        'fichas': ['Recife', 'Unifafire', '3º período'],
        'faltam': 'PRÓXIMA META', 'fofura': 'FOFURA', 'maximo': 'MÁX', 'sono': 'SONO',
        'dica': 'Clique num ícone e me dê', 'dica_xp': '+10 XP',
        'secoes': {'sobre': 'Sobre mim', 'agora': 'Agora', 'projetos': 'Projetos', 'conquistas': 'Conquistas', 'atividade': 'Atividade',
                   'filosofia': 'Filosofia', 'contato': 'Contato'},
        'etiquetas': ['Design', 'Frontend', 'Jogos', 'Pixel art', 'Filosofia'],
        'missao': 'MISSÃO', 'missoes_titulo': 'MISSÕES',
        'missoes': [('Análise e Desenvolvimento', 'de Sistemas', 'Unifafire · 3º período'),
                    ('Carnarcade no celular,', 'versão para Android', 'Python + Pygame'),
                    ('Aplicativo', 'Água em Dia', 'em desenvolvimento')],
        'minha': ['Lugar da Mel.'],
        'codigo': 'VER CÓDIGO ▸',
        'projetos': {
            'remaster': ('JOGO · PC', 'Carnarcade Remaster', 'Plataforma em pixel art no carnaval do Recife: seis fases e a luta contra o Rei do Lixo.', ['Python', 'Pygame', 'Pixel art']),
            'mobile': ('JOGO · ANDROID', 'Carnarcade Mobile', 'O mesmo carnaval no celular, com botões na tela e APK gerado pelo GitHub.', ['Python', 'Pygame', 'Android']),
            'primeiro': ('ONDE COMEÇOU', 'Carcnarcade', 'A primeira versão do jogo, feita em Python no 1º período da faculdade.', ['Python', '1º período']),
            'perfil': ('ESTA PÁGINA', 'Este perfil', 'Um joguinho dentro do README: cenário, XP e a Mel, tudo gerado em Python.', ['Python', 'SVG', 'Pixel art']),
        },
        'desbloqueada': '★ CONQUISTA DESBLOQUEADA', 'secreta': '★ CONQUISTA SECRETA',
        'conquistas': {'cartucho': ('Primeiro jogo publicado', 'Carcnarcade, no 1º período'),
                       'celular': ('Do PC para o bolso', 'Carnarcade rodando no Android')},
        'segredo': ('Rainha da Soneca', 'A Mel dorme em qualquer lugar'),
        'frases': ['Mire nas estrelas, assim, se você cair, aterrissa em uma nuvem.',
                   'Estou em busca da grandeza, a excelência é o mínimo necessário.',
                   'Eu sou o melhor até agora, e ainda assim, o meu melhor está por vir.',
                   'Se não te assusta, você não está sonhando grande o suficiente.'],
        'conversa': 'Opa, eaí! Valeu por passar aqui. Quer trocar uma ideia sobre código, games ou filosofia? Me chama!',
        'latido': ['Au! Au!', '(tradução: chama ele)'],
        'rodape': ['Fim do passeio!', 'Volta sempre.', '(traz petisco)'],
        'nota': 'feito em Python, pixel por pixel, com pelo da Mel no teclado',
        'patas': {'carinho': 'Carinho na Mel', 'petisco': 'Petisco pra Mel'},
        'alt_cena': ('Pedro em pixel art no setup dele, digitando, com a Mel do lado', 'Pedro em pixel art dormindo no setup dele, com a Mel do lado'),
        'alt_corrida': 'A Mel correndo atrás da bolinha',
    },
    'en': {
        'idioma': 'PT-BR', 'idioma_alt': 'Ler em português',
        'dona': 'Mel',
        'oi': ['Psst! This is my human.', 'He makes the games, I run security.'],
        'oi_noite': ['Shh! He fell asleep on the keyboard.', "I'm on guard. Sort of."],
        'cargo': 'DESIGNER & FRONTEND DEV',
        'resumo': ['Systems student who loves', 'making software and games.'],
        'acordado': 'Online · making something new', 'dormindo': 'Sleeping · back at 8am',
        'fichas': ['Recife', 'Unifafire', '3rd term'],
        'faltam': 'NEXT GOAL', 'fofura': 'CUTE', 'maximo': 'MAX', 'sono': 'SLEEP',
        'dica': 'Click an icon to give me', 'dica_xp': '+10 XP',
        'secoes': {'sobre': 'About me', 'agora': 'Right now', 'projetos': 'Projects', 'conquistas': 'Achievements', 'atividade': 'Activity',
                   'filosofia': 'Philosophy', 'contato': 'Contact'},
        'etiquetas': ['Design', 'Frontend', 'Games', 'Pixel art', 'Philosophy'],
        'missao': 'QUEST', 'missoes_titulo': 'QUESTS',
        'missoes': [('Systems Analysis', 'and Development', 'Unifafire · 3rd term'),
                    ('Carnarcade on phones,', 'the Android version', 'Python + Pygame'),
                    ('Água em Dia,', 'a mobile app', 'in development')],
        'minha': ['Mel\'s spot.'],
        'codigo': 'SOURCE ▸',
        'projetos': {
            'remaster': ('GAME · PC', 'Carnarcade Remaster', "Pixel art platformer set in Recife's carnival: six levels and a fight with the Trash King.", ['Python', 'Pygame', 'Pixel art']),
            'mobile': ('GAME · ANDROID', 'Carnarcade Mobile', 'The same carnival on a phone, with touch buttons and an APK built by GitHub.', ['Python', 'Pygame', 'Android']),
            'primeiro': ('WHERE IT BEGAN', 'Carcnarcade', 'The first version of the game, made in Python in my 1st term at college.', ['Python', '1st term']),
            'perfil': ('THIS PAGE', 'This profile', 'A little game inside a README: scene, XP and Mel, all generated in Python.', ['Python', 'SVG', 'Pixel art']),
        },
        'desbloqueada': '★ ACHIEVEMENT UNLOCKED', 'secreta': '★ SECRET ACHIEVEMENT',
        'conquistas': {'cartucho': ('First published game', 'Carcnarcade, in my 1st term'),
                       'celular': ('From PC to pocket', 'Carnarcade running on Android')},
        'segredo': ('Queen of Naps', 'Mel can sleep anywhere'),
        'frases': ['Aim for the stars, so if you fall, you land on a cloud.',
                   'I am after greatness, excellence is the bare minimum.',
                   'I am the best so far, and still, my best is yet to come.',
                   'If it does not scare you, you are not dreaming big enough.'],
        'conversa': 'Hey! Thanks for stopping by. Want to talk about code, games or philosophy? Hit me up!',
        'latido': ['Woof! Woof!', '(translation: text him)'],
        'rodape': ['End of the walk!', 'Come back soon.', '(bring treats)'],
        'nota': 'made in Python, pixel by pixel, with Mel\'s fur on the keyboard',
        'patas': {'carinho': 'Pet Mel', 'petisco': 'Give Mel a treat'},
        'alt_cena': ('Pixel art Pedro typing at his setup, with Mel, his Maltese, beside him', 'Pixel art Pedro asleep at his setup, with Mel, his Maltese, beside him'),
        'alt_corrida': 'Mel running after her ball',
    },
}

BOTOES = {'email': 'E-MAIL', 'instagram': 'INSTAGRAM', 'discord': 'DISCORD', 'github': 'GITHUB'}
