# Referências documentais e técnicas

## Fontes do projeto (prioridade máxima)

1. **Documentação de Arquitetura — Backend, E-commerce para Revendedoras de Cosméticos**, versão 1.0, 7 páginas. Define monólito modular, Clean Architecture, stack, estruturas de diretórios, responsabilidades, módulos da API, regras de dependência, escopo e pontos abertos.
2. **Engenharia de Requisitos e Sprints — Plataforma de E-commerce para Revendedoras de Cosméticos**, 23 páginas. Define RF-01 a RF-09, RNF-01 a RNF-08, fluxo de pagamento, falhas/compensações, estados e execução por sprint.
3. **Planejamento de Sprints por Nível de Prioridade**, 5 páginas. Define P0/P1/P2/P3, ordem de sprints, divisão frontend/backend, fluxo mínimo de compra e recomendação de validar integração e qualidade desde o início.
4. **arquitetura.jpeg** e **representacao_arquitetural.jpeg**. Referências visuais para árvore de diretórios e regra de dependência apontando para o centro.

Quando um requisito nos documentos divergir de uma proposta técnica deste pacote, prevalece a fonte do projeto, salvo decisão formal de mudança registrada.

## Referências técnicas oficiais consultadas em 21/11/2026

- Python — status das versões: https://devguide.python.org/versions/ . A série 3.14 consta em fase de correções (`bugfix`); usar o último patch 3.14.x disponível e fixar a versão do ambiente.
- Python — releases: https://www.python.org/doc/versions/ . Na consulta de 21/11/2026, Python 3.14.10 era a versão 3.14 mais recente listada.
- FastAPI — release notes: https://fastapi.tiangolo.com/release-notes/ . O suporte a Python 3.14 foi registrado nas notas da versão 0.118.3; usar versão atual compatível, não fixar um número antigo copiado deste documento.
- FastAPI — dependências com `yield`: https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/ . Referência para ciclo de vida de dependências/sessões.
- FastAPI — Docker: https://fastapi.tiangolo.com/deployment/docker/ . Exemplo oficial já utiliza imagem `python:3.14`.

## Limites

Essas referências orientam compatibilidade e uso do framework, mas não substituem a decisão de versões no lockfile nem a consulta à documentação do gateway escolhido. O plano não fixa o provedor Pix porque os documentos do projeto deixam essa decisão aberta.
