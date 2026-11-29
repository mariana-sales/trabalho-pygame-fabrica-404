# Ritmo de Fases e Infinito

Parâmetros concentrados em `src/config.py`. A avaliação dos defeitos, a decisão
correta, a recomendação da IA e a pontuação da lógica da Mariana foram examinadas
e preservadas. O ajuste afeta ritmo e prazos, sem vantagens por skin.

| Parâmetro | Antes | Agora |
|---|---:|---:|
| Intervalo inicial entre produtos | 1,8 s | 3,0 s |
| Redução do intervalo por nível | nenhuma | 0,12 s |
| Menor intervalo entre produtos | 1,8 s fixo | 1,5 s |
| Prazo para chegar à faixa após entrar na zona | 2,0 s | 3,5 s |
| Prazo inicial de decisão | 4,0 s | 6,0 s |
| Redução do prazo de decisão por nível | 0,35 s | 0,30 s |
| Menor prazo de decisão | 1,6 s | 2,4 s |
| Aumento de velocidade por nível | +0,18× | +0,10× |
| Produtos concluídos por aumento no Infinito | 5 a 8 | 8 a 12 |

O primeiro produto continua sendo liberado imediatamente. Cada esteira comporta
um produto ativo; os demais chegam respeitando o novo intervalo e as vagas.
O prazo de chegada só conta quando o produto alcança a zona. Ao chegar à faixa,
o inspetor inicia o prazo de decisão daquele produto. Os relógios continuam
independentes, inclusive quando há vários produtos na zona.

O tempo de decisão é atribuído na criação do produto e não é reduzido depois
por uma subida de nível. A barra usa esse limite individual. A velocidade
dos produtos em trânsito acompanha o nível; cada aumento agora é menor.

Quantidade por fase: 10, 15, 15, 20, 20, 25, 25... Níveis aumentam nas fases
3, 5, 7... Em ambos os modos, nível `n` usa decisão `max(2.4, 6 - 0.30*n)`,
velocidade `1 + 0.10*n` e intervalo `max(1.5, 3 - 0.12*n)`.

Revisão estática de sintaxe e dos caminhos de criação/atualização realizada.
Nenhum teste automatizado foi criado ou executado. O ajuste fino de dificuldade
depende dos testes manuais de jogabilidade do usuário.
