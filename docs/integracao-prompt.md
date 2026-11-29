# Integração do prompt e das revisões da loja

Trabalho na branch `Kauan-tela-e-testes-2`, com uma etapa por commit e autoria
Kauan Victor Silva Pereira. A alteração preexistente de `data/recorde.txt`
foi preservada e não incluída nos commits.

## Entregue

1. **Menu industrial, modelo D:** telão com o nome, Infinito à esquerda,
   Fases no centro e Loja à direita. Indicadores menores entre os painéis usam
   recorde e saldo do estado carregado. Inspetor equipado e fábrica visíveis.
   Clique, setas + Enter e atalhos antigos 1/2/3/L compartilham as mesmas ações.
2. **Loja:** nove personagens em ordem crescente de preço, três páginas,
   bustos frontais e sprites de costas correspondentes. Botões de navegação
   visíveis e clicáveis, seleção por clique/setas, PgUp/PgDn, Enter para
   comprar/equipar. Aurora custa 5.000 e GOAT 10.000. IDs e compras antigas
   preservados. Os novos preços só se aplicam a compras futuras.
3. **Ritmo:** mais tempo no início de ambos os modos e progressão mais suave.
   Intervalo inicial 1,8 → 3 s, chegada à faixa 2 → 3,5 s e decisão 4 → 6 s.
   [Tabela completa e fórmulas](balanceamento.md). Quantidades 10, 15, 15,
   20, 20... preservadas, com aumento de nível nas fases 3, 5, 7...
4. **Tela final:** todos os erros em ordem, um por página, com produto, faixa,
   fase, escolha/expiração, resposta correta, defeitos e recomendação da IA.
   O registro nasce no ponto único de finalização do produto, depois da guarda
   contra itens já removidos. A lista de defeitos é copiada. Novas partidas
   zeram o histórico; fases da mesma sessão o preservam. Estatísticas e
   opções de reiniciar/menu continuam visíveis.

## Artes

Os nove nomes e caminhos estão no [catálogo](../assets/imagens/inspetores/README.md).
Foram incorporados `davi_frente.png`, `yasmin_frente.png` e `rafael_frente.png`
diretamente da página 2 de `Fabrica_404_Decisoes_e_Melhorias.pdf`, com máscaras
alfa. Seus pares `davi_costas.png`, `yasmin_costas.png` e `rafael_costas.png`
foram gerados com a ferramenta integrada, usando esses retratos e a câmera do
sprite original como referência. Os prompts estão em
`assets/imagens/inspetores/prompts-personagens-pdf.json`.

As artes anteriores de Helena, Caio, Lívia, Bruno, Aurora e GOAT continuam
integradas. A adaptação de GOAT a partir do PDF foi autorizada pelo usuário
na etapa anterior; a versão antiga não foi usada como substituição silenciosa.
Não ficou arquivo obrigatório pendente para esta entrega. O menu usa o fundo
existente e painéis desenhados pelo Pygame, adaptados à composição do PDF.

## Conferência realizada

- Sintaxe dos módulos com `ast.parse`, sem executar partidas ou testes.
- Revisão do caminho menu → modo/loja → menu e reinício; geometria de clique
  compartilhada com o desenho.
- Revisão de IDs persistidos, preços e arquivos de arte.
- Revisão do ponto único de erro, cópia dos dados e reinicialização do histórico.
- PNGs carregados, transparência e alinhamento conferidos.
- Prévias visuais em 800 × 600: `output/integracao-prompt/` e
  `output/loja-inspetores/`. Os saldos, compras e erros dessas imagens são
  fictícios; as prévias não escrevem no perfil ou recorde real.
- `git diff --check`.

## Validação manual pendente

Não foram criados nem executados testes automatizados nesta etapa, conforme
solicitado. O usuário fará a validação jogando:

- Abrir cada opção por clique, setas + Enter e números; voltar ao menu.
- Navegar pelas três páginas da loja, comprar, equipar e reabrir o aplicativo.
- Avaliar o ritmo inicial e a progressão de Fases e Infinito com várias esteiras.
- Cometer erros por escolha e por ambos os prazos; conferir cada página final.
- Reiniciar e confirmar que o histórico anterior não aparece na nova partida.
