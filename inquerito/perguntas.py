"""
Definição dos dois questionários.

Para mudar o tema da pesquisa basta editar este ficheiro: textos, opções,
ordem das perguntas. Não é preciso mexer em mais nada — o formulário, a base
de dados, os filtros e o CSV adaptam-se automaticamente.

Tipos de pergunta:
  unica    -> escolha única (botões de rádio)
  multipla -> escolha múltipla (caixas de seleção)
  escala   -> escala de 1 a 5 (use "rotulos" para os extremos)
  texto    -> resposta curta
  longo    -> resposta longa (comentário)
"""

ESCALA_QUALIDADE = ("1 = Muito mau", "5 = Muito bom")
ESCALA_ACORDO = ("1 = Discordo totalmente", "5 = Concordo totalmente")
ESCALA_SATISFACAO = ("1 = Nada satisfeito", "5 = Muito satisfeito")

QUESTIONARIOS = {
    # ------------------------------------------------------------------
    "consumidores": {
        "titulo": "Questionário aos Consumidores",
        "subtitulo": "Serviço de água e saneamento – EPAS Luena",
        "introducao": (
            "Este questionário faz parte de uma pesquisa académica sobre a "
            "qualidade do serviço de água e a comunicação de problemas à EPAS "
            "em Luena. É anónimo, demora cerca de 5 minutos e as respostas "
            "serão usadas apenas para fins de investigação."
        ),
        "perguntas": [
            {"id": "p1", "texto": "Qual é a sua faixa etária?", "tipo": "unica",
             "opcoes": ["Menos de 18 anos", "18–25 anos", "26–35 anos",
                        "36–50 anos", "Mais de 50 anos"]},
            {"id": "p2", "texto": "Qual é o seu género?", "tipo": "unica",
             "opcoes": ["Masculino", "Feminino", "Prefiro não responder"]},
            {"id": "p3", "texto": "Em que bairro ou zona de Luena vive?",
             "tipo": "texto"},
            {"id": "p4", "texto": "Qual é o seu tipo de ligação à rede de água?",
             "tipo": "unica",
             "opcoes": ["Ligação domiciliária (torneira em casa)",
                        "Ligação no quintal / partilhada com vizinhos",
                        "Chafariz público",
                        "Não tenho ligação à rede da EPAS"]},
            {"id": "p5", "texto": "Que fontes de água utiliza no dia a dia? (pode escolher várias)",
             "tipo": "multipla",
             "opcoes": ["Rede da EPAS", "Camião-cisterna", "Poço / furo",
                        "Rio / lagoa", "Água engarrafada", "Outra"]},
            {"id": "p6", "texto": "Com que frequência recebe água da rede?",
             "tipo": "unica",
             "opcoes": ["Todos os dias", "Alguns dias por semana",
                        "Uma vez por semana", "Raramente", "Nunca"]},
            {"id": "p7", "texto": "Quantas horas por dia, em média, tem água na torneira?",
             "tipo": "unica",
             "opcoes": ["Menos de 2 horas", "2 a 4 horas", "5 a 8 horas",
                        "Mais de 8 horas", "O dia todo"]},
            {"id": "p8", "texto": "Como avalia a qualidade da água (cor, cheiro, sabor)?",
             "tipo": "escala", "rotulos": ESCALA_QUALIDADE},
            {"id": "p9", "texto": "Já comunicou algum problema (fuga, falta de água, avaria) à EPAS?",
             "tipo": "unica", "opcoes": ["Sim", "Não"]},
            {"id": "p10", "texto": "Se sim, por que meio comunicou? (pode escolher vários)",
             "tipo": "multipla", "obrigatoria": False,
             "opcoes": ["Pessoalmente nos escritórios", "Telefone", "WhatsApp",
                        "Através de um vizinho / líder comunitário",
                        "Nunca comuniquei"]},
            {"id": "p11", "texto": "Quanto tempo a EPAS demorou, em regra, a resolver o problema?",
             "tipo": "unica",
             "opcoes": ["Menos de 24 horas", "1 a 3 dias", "4 a 7 dias",
                        "Mais de uma semana", "Nunca foi resolvido",
                        "Não se aplica"]},
            {"id": "p12", "texto": "Qual o seu grau de satisfação com a forma como os problemas são resolvidos?",
             "tipo": "escala", "rotulos": ESCALA_SATISFACAO},
            {"id": "p13", "texto": "A EPAS informa-o com antecedência sobre cortes ou avarias.",
             "tipo": "escala", "rotulos": ESCALA_ACORDO},
            {"id": "p14", "texto": "Sabe quais são os canais oficiais para apresentar uma reclamação?",
             "tipo": "unica",
             "opcoes": ["Sim, conheço todos", "Conheço alguns", "Não conheço nenhum"]},
            {"id": "p15", "texto": "Usaria uma plataforma online para comunicar problemas e acompanhar o estado da resolução?",
             "tipo": "unica",
             "opcoes": ["Sim, com certeza", "Provavelmente sim", "Talvez",
                        "Provavelmente não", "Não"]},
            {"id": "p16", "texto": "Que sugestões daria para melhorar o serviço da EPAS?",
             "tipo": "longo", "obrigatoria": False},
        ],
    },
    # ------------------------------------------------------------------
    "funcionarios": {
        "titulo": "Entrevista aos Funcionários",
        "subtitulo": "Tratamento de notificações e problemas – EPAS Luena",
        "introducao": (
            "Este formulário recolhe a perspetiva dos funcionários sobre a forma "
            "como os problemas dos clientes são recebidos, encaminhados e "
            "resolvidos. É confidencial: o nome não é pedido e os resultados "
            "são analisados apenas em conjunto."
        ),
        "perguntas": [
            {"id": "f1", "texto": "Em que departamento trabalha?", "tipo": "unica",
             "opcoes": ["Atendimento ao cliente", "Área técnica / Manutenção",
                        "Distribuição de água", "Tratamento (ETA)",
                        "Comercial / Faturação", "Administração", "Outro"]},
            {"id": "f2", "texto": "Qual é a sua função ou cargo?", "tipo": "texto"},
            {"id": "f3", "texto": "Há quanto tempo trabalha na empresa?", "tipo": "unica",
             "opcoes": ["Menos de 1 ano", "1 a 3 anos", "4 a 10 anos",
                        "Mais de 10 anos"]},
            {"id": "f4", "texto": "Como recebe normalmente os problemas comunicados pelos clientes? (pode escolher vários)",
             "tipo": "multipla",
             "opcoes": ["Pessoalmente ao balcão", "Telefone", "WhatsApp",
                        "Ordem do chefe / superior", "Livro de registo",
                        "Outro"]},
            {"id": "f5", "texto": "Quantos problemas / notificações trata, em média, por semana?",
             "tipo": "unica",
             "opcoes": ["Menos de 5", "5 a 15", "16 a 30", "Mais de 30"]},
            {"id": "f6", "texto": "Quais são os problemas mais frequentes? (pode escolher vários)",
             "tipo": "multipla",
             "opcoes": ["Fugas / rotura de tubagens", "Falta de água",
                        "Baixa pressão", "Água suja ou com mau cheiro",
                        "Contadores avariados", "Erros de faturação",
                        "Ligações ilegais", "Esgotos / saneamento"]},
            {"id": "f7", "texto": "Quanto tempo demora, em regra, a resolver um problema?",
             "tipo": "unica",
             "opcoes": ["Menos de 24 horas", "1 a 3 dias", "4 a 7 dias",
                        "Mais de uma semana"]},
            {"id": "f8", "texto": "Os materiais e ferramentas disponíveis são suficientes.",
             "tipo": "escala", "rotulos": ESCALA_ACORDO},
            {"id": "f9", "texto": "Existe transporte / viaturas suficientes para ir ao local do problema.",
             "tipo": "escala", "rotulos": ESCALA_ACORDO},
            {"id": "f10", "texto": "Recebeu formação para atender e resolver problemas dos clientes?",
             "tipo": "unica",
             "opcoes": ["Sim, regularmente", "Sim, uma vez", "Não"]},
            {"id": "f11", "texto": "A comunicação entre departamentos é rápida e eficaz.",
             "tipo": "escala", "rotulos": ESCALA_ACORDO},
            {"id": "f12", "texto": "Como são registados atualmente os problemas?",
             "tipo": "unica",
             "opcoes": ["Livro / papel", "Folha de Excel",
                        "Mensagens (WhatsApp)", "Sistema informático",
                        "Não há registo"]},
            {"id": "f13", "texto": "Quais são as maiores dificuldades no seu trabalho? (pode escolher várias)",
             "tipo": "multipla",
             "opcoes": ["Falta de material", "Falta de transporte",
                        "Falta de informação sobre o problema",
                        "Demora na autorização", "Falta de pessoal",
                        "Falta de registo / histórico",
                        "Clientes sem forma de contacto"]},
            {"id": "f14", "texto": "É fácil saber em que estado está um problema já comunicado (pendente, em curso, resolvido).",
             "tipo": "escala", "rotulos": ESCALA_ACORDO},
            {"id": "f15", "texto": "Um sistema digital de registo e acompanhamento de problemas ajudaria o seu trabalho.",
             "tipo": "escala", "rotulos": ESCALA_ACORDO},
            {"id": "f16", "texto": "Que funcionalidades seriam mais úteis? (pode escolher várias)",
             "tipo": "multipla",
             "opcoes": ["Receber o problema já com localização",
                        "Atribuição automática ao departamento",
                        "Estado e histórico de cada caso",
                        "Avisos / notificações", "Relatórios e estatísticas",
                        "Mensagens com o cliente"]},
            {"id": "f17", "texto": "Qual é o seu nível de à-vontade com computador / telemóvel / internet?",
             "tipo": "unica",
             "opcoes": ["Muito bom", "Bom", "Razoável", "Fraco", "Nenhum"]},
            {"id": "f18", "texto": "Que sugestões ou comentários gostaria de deixar?",
             "tipo": "longo", "obrigatoria": False},
        ],
    },
}
