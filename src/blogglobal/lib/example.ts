import type { BlogArticle } from './blog';

// Apenas a matéria inicial do editor; não é publicada automaticamente.
export const exampleArticle: Pick<BlogArticle, 'title' | 'summary' | 'document'> = {
  "title": "Ideias que ganham vida na sala de aula.",
  "summary": "Reflexões, experiências e novas possibilidades para ensinar. Um espaço para compartilhar o que inspira a sua próxima aula.",
  "document": {
    "eyebrow": "O blog de quem ensina",
    "caption": "Cada ideia pode ser o começo de uma nova forma de ensinar.",
    "navigation": [
      "Início",
      "Artigos",
      "Sobre",
      "Contato"
    ],
    "tags": [
      "#Educação",
      "#Planejamento",
      "#Tecnologia",
      "#Professores"
    ],
    "image": "",
    "cards": [],
    "blocks": [
      {
        "text": "Matéria de exemplo · MentorMind",
        "format": "label",
        "size": "label"
      },
      {
        "text": "Uma boa aula começa com uma pergunta.",
        "format": "title",
        "size": "title"
      },
      {
        "text": "Antes do roteiro, da atividade e dos materiais, existe uma ideia: o que queremos que a turma descubra hoje?",
        "format": "lead",
        "size": "lead"
      },
      {
        "text": "Planejar uma aula pode começar de um jeito simples. Uma pergunta no quadro, uma situação do cotidiano ou uma curiosidade trazida pelos estudantes já oferecem um ponto de partida. O desafio é transformar esse começo em um caminho que faça sentido para quem aprende.",
        "format": "body",
        "size": "body"
      },
      {
        "text": "Imagine uma professora que quer conversar sobre o uso da água. Em vez de começar por uma lista de conceitos, ela pergunta: em quais momentos usamos água antes de chegar à escola? As respostas aproximam o tema da experiência da turma e ajudam a escolher os próximos passos.",
        "format": "body",
        "size": "body"
      },
      {
        "text": "Começar pelo que a turma já conhece",
        "format": "subtitle",
        "size": "subtitle"
      },
      {
        "text": "Nesse exemplo, o planejamento nasce da conversa. A professora pode organizar as ideias no quadro, propor uma comparação entre hábitos ou convidar pequenos grupos a pensar em perguntas novas. Não é preciso acrescentar muitos recursos: o importante é definir o que a atividade convida os estudantes a observar.",
        "format": "body",
        "size": "body"
      },
      {
        "text": "Se houver apenas papel e lápis, cada grupo pode criar um mapa da sua rotina. Com mais tempo, a proposta pode incluir uma investigação em casa. O plano se adapta às condições disponíveis, sem perder a pergunta que deu origem à aula.",
        "format": "body",
        "size": "body"
      },
      {
        "text": "Um plano não precisa prever todas as respostas. Ele pode abrir espaço para boas descobertas.",
        "format": "quote",
        "size": "quote"
      },
      {
        "text": "Deixar espaço para o inesperado",
        "format": "subtitle",
        "size": "subtitle"
      },
      {
        "text": "Durante a atividade, pode surgir uma dúvida que muda a direção da conversa. Ter um objetivo claro ajuda a decidir se vale explorar essa descoberta naquele momento ou guardá-la para outro encontro. O roteiro continua sendo um apoio, enquanto o olhar de quem ensina orienta as escolhas.",
        "format": "body",
        "size": "body"
      },
      {
        "text": "No encerramento, a pergunta inicial volta ao quadro. O que a turma diria agora? O que ficou diferente? Registrar essas respostas é uma maneira de retomar o percurso e pensar no que pode vir depois.",
        "format": "body",
        "size": "body"
      },
      {
        "text": "O próximo plano começa com a sua experiência",
        "format": "subtitle",
        "size": "subtitle"
      },
      {
        "text": "Depois da aula, vale anotar o que funcionou, o que precisou de mais tempo e quais ideias merecem uma nova tentativa. Esses pequenos registros ajudam a construir um repertório próprio. A próxima aula não começa do zero: ela carrega as descobertas de quem ensina e de quem aprende.",
        "format": "body",
        "size": "body"
      }
    ]
  }
};
