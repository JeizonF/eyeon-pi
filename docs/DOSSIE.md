# Dossiê técnico — EyeOn Lab

**Projeto integrador:** EyeOn — Dispositivo para auxiliar na socialização de pessoas com deficiência motora e/ou na fala baseado no movimento dos olhos
**Disciplina âncora:** Programação de Sistemas para Internet (PSI)
**Orientador:** Francisco das Chagas Souza Junior
**Integrantes:** Jeizon Gomes da Silva Filho · Athila Raffael Silva Batista · Gabriel Medeiros Dantas

**Tecnologias:** Flask, SQLAlchemy 2 (ORM com `Mapped`/`mapped_column` e sessão via `nova_sessao()`), SQLite e Jinja2, no mesmo padrão do projeto Yuri Suplementos (camadas `models`, `services`, `blueprints` e `templates`).

---

## 1. Problema, escopo e requisitos

**Contexto.** O EyeOn é um dispositivo vestível que detecta movimentos oculares (piscadas, esquerda, direita, cima, baixo) por sinais biológicos e os classifica com SVM. Para saber se ele funciona e onde melhorar, é preciso registrar **quem testou**, **qual movimento foi testado**, **quantos acertos** houve e **o que fazer para melhorar**.

**Problema.** Sem um registro, os resultados dos testes ficam dispersos (planilhas, anotações), o que dificulta comparar usuários e movimentos.

**Público.** A equipe do projeto e o orientador, que cadastram os participantes e registram as sessões de teste.

**Escopo.** Aplicação web pequena com duas entidades relacionadas (Usuario 1:N Avaliacao). Não inclui autenticação, integração em tempo real com o hardware nem gráficos avançados.

**Funcionalidades**
- Cadastrar e listar usuários; excluir usuário (com restrição).
- Cadastrar, listar, editar e excluir avaliações.
- Escolher o usuário em lista suspensa ao registrar uma avaliação.
- Exibir o nome do usuário (não o ID) nas avaliações.
- Filtrar avaliações por usuário e/ou tipo de teste.
- Resumo: assertividade por tipo de teste e quantidade de avaliações por usuário.

**Regras de negócio**
- RN1. `acertos` não pode ser maior que `total_tentativas`.
- RN2. `total_tentativas` deve ser maior que zero e `acertos` não pode ser negativo.
- RN3. Não é permitido excluir usuário que possua avaliações.
- RN4. Nome e condição são obrigatórios (não podem ser só espaços); idade entre 0 e 120.
- RN5. A data do teste não pode estar no futuro; o tipo de teste deve ser um dos valores válidos (piscada, esquerda, direita, cima, baixo, normal).

---

## 2. Modelagem dos dados

### DER (cardinalidades)

```mermaid
erDiagram
    USUARIO ||--o{ AVALIACAO : "realiza (1:N)"
    USUARIO {
        int id PK
        string nome
        int idade
        string condicao
        date data_cadastro
    }
    AVALIACAO {
        int id PK
        int usuario_id FK
        date data_teste
        string tipo_teste
        int total_tentativas
        int acertos
        text observacoes
        text sugestao_melhoria
    }
```

Um usuário realiza **zero ou várias** avaliações; cada avaliação pertence a **exatamente um** usuário.

### Modelo relacional

```
usuario   (id PK, nome, idade, condicao, data_cadastro)
avaliacao (id PK, usuario_id FK -> usuario.id, data_teste, tipo_teste,
           total_tentativas, acertos, observacoes, sugestao_melhoria)
```

---

## 3. Dicionário de dados e integridade

### Tabela `usuario` (classe `Usuario` em `models/entidades.py`)
| Campo | Tipo | Restrições | Justificativa |
|---|---|---|---|
| id | INTEGER | PK, autoincremento | Identificador único |
| nome | VARCHAR(100) | NOT NULL | Identifica o participante |
| idade | INTEGER | NOT NULL; validada de 0 a 120 | Perfil do participante |
| condicao | VARCHAR(100) | NOT NULL | Distingue voluntários de pessoas com deficiência (relevante para analisar resultados) |
| data_cadastro | DATE | NOT NULL; padrão = hoje | Rastreabilidade |

### Tabela `avaliacao` (classe `Avaliacao` em `models/entidades.py`)
| Campo | Tipo | Restrições | Justificativa |
|---|---|---|---|
| id | INTEGER | PK, autoincremento | Identificador único |
| usuario_id | INTEGER | FK → usuario.id; NOT NULL | Garante que toda avaliação pertença a um usuário existente |
| data_teste | DATE | NOT NULL | Permite acompanhar evolução |
| tipo_teste | VARCHAR(20) | NOT NULL; valores controlados na validação | Corresponde às classes do classificador |
| total_tentativas | INTEGER | NOT NULL; CHECK > 0 | Evita divisão por zero no cálculo |
| acertos | INTEGER | NOT NULL; CHECK 0 ≤ acertos ≤ total_tentativas | Impede assertividade acima de 100% (RN1/RN2) |
| observacoes | TEXT | NOT NULL; padrão vazio | O que falhou |
| sugestao_melhoria | TEXT | NOT NULL; padrão vazio | Como melhorar |

A **assertividade** não é gravada: é calculada por `calcular_assertividade(acertos, total)` (em `services/validacao.py`) = acertos ÷ total × 100, exposta como propriedade `Avaliacao.assertividade`. Assim não existe dado redundante que possa ficar inconsistente. A integridade referencial é reforçada em `database.py`, que liga `PRAGMA foreign_keys=ON` a cada conexão (o SQLite não aplica FK por padrão).

---

## 4. Funcionamento: uma entrada válida e uma inválida

### Entrada válida: registrar avaliação (usuário 1, piscada, 20 tentativas, 18 acertos)
1. **Formulário:** `blueprints/avaliacao/templates/avaliacao_form.html` envia `POST /avaliacoes/nova`.
2. **Rota:** `blueprints/avaliacao/routes.py`, função `nova()`.
3. **Validação:** `services/validacao.py`, função `validar_avaliacao(form)`, converte os campos, aplica as regras e devolve `(dados, [])`.
4. **Serviço e banco:** `services/avaliacao_service.py`, função `criar_avaliacao(dados)`, abre `nova_sessao()`, confere se o usuário existe, cria `Avaliacao(**dados)` e faz `commit` → `INSERT` na tabela `avaliacao`. Retorna `Result(True, "Avaliação salva com sucesso.")`.
5. **Resposta:** a rota exibe a mensagem com `flash` e redireciona para `GET /avaliacoes` (`avaliacoes.html`), que mostra o nome do usuário e a assertividade 90.0%.

### Entrada inválida: 15 acertos em 10 tentativas
1. Mesmo formulário e rota `nova()`.
2. `validar_avaliacao(form)` detecta `acertos > total` e devolve o erro "Regra de negócio: acertos não pode ser maior que o total de tentativas."
3. **O serviço nem é chamado**: nada é gravado (sem `INSERT`, sem `commit`).
4. A rota exibe a mensagem com `flash` e reapresenta o formulário **com os valores digitados**, para o usuário corrigir.

---

## 5. Consultas SQL comentadas

**Consulta 1 (entre tabelas relacionadas):** lista as avaliações de um usuário com o nome dele (no ORM: `select(Avaliacao).options(joinedload(Avaliacao.usuario))` em `listar_avaliacoes`).
```sql
SELECT u.nome, a.tipo_teste, a.acertos, a.total_tentativas
FROM avaliacao a
JOIN usuario u ON u.id = a.usuario_id   -- liga cada avaliação ao seu usuário (FK)
WHERE u.nome = 'Carlos Eduardo Rocha'
ORDER BY a.data_teste;
```
Resultado obtido com os dados de demonstração:
```
Carlos Eduardo Rocha | piscada | 44 | 50
Carlos Eduardo Rocha | baixo   | 19 | 30
Carlos Eduardo Rocha | normal   | 15 | 20
```

**Consulta 2 (resumo):** assertividade geral por tipo de teste, da pior para a melhor (no ORM: `assertividade_por_tipo` em `services/resumo_service.py`).
```sql
SELECT tipo_teste, COUNT(*) AS qtd,
       ROUND(SUM(acertos) * 100.0 / SUM(total_tentativas), 1) AS assertividade
FROM avaliacao
GROUP BY tipo_teste
ORDER BY assertividade;   -- os primeiros são os que mais precisam de melhoria
```
Resultado obtido com os dados de demonstração:
```
baixo    | 2 | 65.7
cima     | 2 | 67.5
normal    | 2 | 80.0
direita  | 1 | 85.0
esquerda | 2 | 88.8
piscada  | 3 | 94.4
```

---

## 6. Registro de testes

Executados com `pytest -v` (arquivo `tests/test_app.py`, banco temporário): **9 passed**.

| ID | Operação | Entrada | Resultado esperado | Resultado observado |
|---|---|---|---|---|
| T1 | Cadastro válido de usuário | nome "Ana Teste", idade 30 | Mensagem de sucesso; 1 usuário no banco | Passou |
| T2 | Campo só com espaços | nome "    " | Erro; nada gravado | Passou |
| T3 | Formato inválido | idade "abc" | Erro "deve ser um número inteiro"; nada gravado | Passou |
| T4 | Regra de negócio | 15 acertos em 10 tentativas | Erro; nenhuma avaliação gravada | Passou |
| T5 | Relacionamento exibido | avaliação 18/20 do usuário "Maria Exemplo" | Listagem mostra o nome e 90.0% | Passou |
| T6 | Filtro com e sem correspondência | tipo "cima" e tipo "normal" | Com: mostra o registro. Sem: "Nenhuma avaliação encontrada" | Passou |
| T7 | Exclusão bloqueada | excluir usuário com avaliação | Mensagem de bloqueio; usuário mantido | Passou |
| T8 | Edição | alterar acertos de 18 para 10 | Valor atualizado no banco | Passou |
| T9 | Exclusão | excluir avaliação | 0 avaliações no banco | Passou |

Também foi feita uma verificação automática com o banco populado pelo `seed.py`: as telas de resumo, usuários, avaliações (com e sem filtro), nova avaliação e edição responderam com status 200.

Teste manual no navegador: _a ser registrado pelo grupo, se realizado (não inventar resultados)._

---

## 7. Rastreabilidade dos requisitos

| Requisito | Evidência | Estado |
|---|---|---|
| R1 — 2 entidades 1:N, PK/FK, tipos e restrições | `models/entidades.py` (Usuario, Avaliacao, ForeignKey, CheckConstraint) | Atendido |
| R1 — persistência após reiniciar | SQLite em `database.db` (`database.py`) | Atendido |
| R1 — criar e popular com dados fictícios | `seed.py` (`criar_banco()` e `popular_banco()`) | Atendido |
| R2.1 — cadastrar/listar das duas entidades | `blueprints/usuario/routes.py` (`novo`, `listar`), `blueprints/avaliacao/routes.py` (`nova`, `listar`) | Atendido |
| R2.2 — editar/excluir da entidade principal | `blueprints/avaliacao/routes.py` (`editar`, `excluir`) | Atendido |
| R2.3 — escolher registro relacionado no formulário | `avaliacao_form.html` (select de usuário) | Atendido |
| R2.4 — exibir dados relacionados | `avaliacoes.html` (`a.usuario.nome`, carregado com `joinedload`) | Atendido |
| R2.5 — busca/filtro | `listar_avaliacoes` em `services/avaliacao_service.py` (usuário e tipo) | Atendido |
| R2.6 — resumo | `services/resumo_service.py` e `resumo.html` | Atendido |
| R3 — campo vazio/espaços | `validar_usuario` (T2) | Atendido |
| R3 — formato inválido | `converter_inteiro` (T3) | Atendido |
| R3 — regra de negócio | RN1 (T4) e RN3 (T7) | Atendido |
| R4 — separação modelos/rotas/templates; GET e POST | `models/`, `blueprints/`, `services/`, `templates/` | Atendido |
| R5 — execução reproduzível | `README.md`, `requirements.txt`, `seed.py` | Atendido |

### Limitações
- Sem autenticação nem controle de acesso.
- Os resultados dos testes são digitados manualmente; não há integração direta com o dispositivo/classificador SVM.
- Não há edição de usuários (o escopo pede CRUD completo apenas da entidade principal).
- Resumo em tabelas com barras simples, sem gráficos.

### Melhorias futuras
- Importar automaticamente os resultados do classificador SVM.
- Gráficos de evolução por usuário e por tipo de teste.
- Matriz de confusão (qual movimento é confundido com qual).
