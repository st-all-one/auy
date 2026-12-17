# auy — integração profunda com IA

> **Estado:** proposta de desenho. Não é contrato, não ativa gate, não autoriza release.
> **Norma:** `../../../AIOA-thesis/tese/`. Em divergência, a tese e os `MODULE.md` de cada crate prevalecem.
> **Relação com os vizinhos:** estende [`06-webmcp-e-mcp.md`](06-webmcp-e-mcp.md), usa o mapa de donos do
> [`04-ecossistema.md`](04-ecossistema.md) e a defesa de borda do [`05-desempenho-e-resiliencia.md`](05-desempenho-e-resiliencia.md).
> **Detalhe por crate:** [vector](../../../vector-auy/docs/design/02-integracao-ia-profunda.md) ·
> [auth](../../../auth-auy/docs/design/02-integracao-ia-profunda.md) ·
> [log](../../../log-auy/docs/design/02-integracao-ia-profunda.md) ·
> [router](../../../router-auy/docs/design/02-integracao-ia-profunda.md) ·
> [html](../../../html-auy/docs/design/30-integracao-ia-profunda.md) ·
> [template](../../../template-auy/docs/design/23-integracao-ia-profunda.md)

## 0. Veredito

Integração profunda com IA não é uma frente separada do framework. É a mesma frente de sempre,
aplicada a uma população nova: **o agente é mais um usuário do produto, e o modelo é mais um
adaptador do papel mundo**.

O framework não deve "ter RAG", "ter MCP" ou "ter AG-UI". Ele deve possuir o que faz qualquer uma
dessas coisas ser segura e composável:

1. **um registro fechado de operações** — ferramenta, evento e botão são projeções da mesma tabela;
2. **portas para o mundo** — modelo, recuperação, pagamento e identidade atrás de adaptadores;
3. **proveniência** — prompt, descritor, modelo e dependência fixados por hash ou commit;
4. **confirmação para efeito consequente** — `dry-run`, diff nomeado e aceite humano;
5. **orçamento** — contexto, tempo, custo e número de ações declarados no contrato.

O que diferencia a entrega: a IA do consumidor final não é um chat colado na página. É uma projeção
tipada da operação, com a mesma semântica da interface humana, o mesmo registro e a mesma prova. A
pergunta de exclusão vale para o agente como população: quem não digita, quem usa leitor de tela,
quem lê em outro idioma e quem não pode pagar por erro continua dentro.

## 1. Regra organizadora

A frase normativa única:

> **Contrato nomeia a operação; adaptador valida; sistema de destino autoriza por requisição.**
> Prompt, documento recuperado, descritor de ferramenta, evento de agente e saída de modelo são
> dados; nenhum deles escolhe verbo, destino ou permissão.
> (`../../../AIOA-thesis/tese/07-confianca.md:7`)

Aplicada às três fronteiras:

| Fronteira | Como IA aparece | Regra |
|---|---|---|
| **Linguagem** | texto do modelo, chunk recuperado, descrição de ferramenta, evento AG-UI | conjunto fechado de `operations`; fora dele, `unmatched.operation` com opções |
| **Efeito** | cobrança, publicação, envio, permissão, deleção, deploy | `dry-run` + diff nomeado + confirmação; destino autoriza por requisição |
| **Proveniência** | modelo, prompt, embedding, engine, dataset | hash ou commit; trilha selada; saída de run não vira memória confiável |

Nenhum campo `ai.*`, `security.*` ou `a11y.*` é criado. IA é propriedade de todas as projeções, não
uma projeção paralela. Se um projetor novo for necessário (por exemplo `agent`), ele é um `kind`
registrado com projetor, golden e ADR — não um campo no manifesto.

```mermaid
flowchart TB
  subgraph Entrada
    U[Humano: teclado, ponteiro, voz, CLI]
    A[Agente: MCP, WebMCP, AG-UI]
  end
  U --> R
  A --> R{registro fechado de operations}
  R -->|desconhecida| E[unmatched.operation + opções válidas]
  R -->|conhecida| V[adaptador valida entrada]
  V --> P[política por requisição]
  P --> C{efeito consequente?}
  C -->|não| X[caso de uso com portas]
  C -->|sim| H[dry-run + diff nomeado + confirmação]
  H --> X
  X --> O[artefato + recibo + trace selada]
  O --> J[projeções: semantic, html, json, agent, trace, cli]
```

A mesma árvore decide a resposta para humano e para agente; o que muda é o projetor e o meio, nunca
a autoridade.

## 2. Mapa das frentes

| Frente | O que é de verdade | Onde o contrato vive | Prova mínima proposta |
|---|---|---|---|
| **MCP** (backend) | ferramenta é projeção da operação; JSON-RPC sobre stdio ou HTTP | `auy gen` emite o registro; `rmcp` é adaptador | ferramenta fora do registro falha com chave recebida e válidas |
| **WebMCP** (página) | a página expõe as mesmas ferramentas ao agente do navegador | `html-auy` emite atributos; `router-auy` serve same-origin | origem fora do manifesto não expõe |
| **AG-UI** | fluxo de eventos do agente para a interface | projetor `agent` sobre o estado selado | evento `tool.proposed` sem `operation.id` é rejeitado |
| **UCP / AP2** | comércio e pagamento agênticos; mandate assinado descreve intenção | `auth-auy` verifica; `operations` cobram | mandate expirado/fora de escopo não autoriza |
| **RAG** | recuperação em tempo de requisição | `vector-auy` (`VectorIndex`, `VectorQuery`, `Hit`) | `ns` aplicado antes da busca; nenhum hit entre tenants |
| **CAG** | cache de contexto longo e estável | composition root / deployment | prefixo byte-idêntico por versão; estado de sessão nunca entra |
| **Fine-tuning** | troca de pesos, não de contrato | papel mundo, artefato fixado | modelo com hash divergente não entra em produção |
| **Retrievals em geral** | uma porta, N fontes | `Retriever` com `why` fechado e `channels` abertos | fonte nova é adaptador, não campo novo |
| **HITL** | confirmação de efeito consequente | máquina de estado da operação | agente não confirma o próprio efeito; retomada idempotente |
| **Evals** | prova de comportamento de IA | golden com modelo fixado | remoção do eval muda o diff, não apenas o relatório |
| **Memória** | gráfico de verdades, não log de conversa | `propose`/`accept` | saída de modelo não vira memória sem aceite |

## 3. Contratos propostos (não normativos hoje)

Os tipos abaixo são proposta de forma. Nenhum existe em código; entram por ADR ligada ao diff, no
crate que possui o domínio, com teste colocalizado.

### 3.1 Registro de operações já é o registro de ferramentas

Não há segundo registro. O `id` da operação é o `toolname`; o schema de entrada é o `Input`; a
descrição é derivada do `MODULE.md`; o efeito é a classe declarada na operação. O adaptador MCP,
WebMCP ou AG-UI só projeta. `dispatch.fail_loud` compara a chave recebida com as válidas.

### 3.2 `AgentEvent` — conjunto fechado

Proposto como enum fechado, projetado para AG-UI no adaptador:

| Evento | Campos mínimos | Invariante |
|---|---|---|
| `run.started` | `run_id` opaco, `operation_scope`, `budget` | não carrega prompt nem identidade crua |
| `text.delta` | `run_id`, sequência, texto | texto é dado; nunca markup |
| `tool.proposed` | `run_id`, `operation_id`, `input_hash` | `operation_id` existe no registro |
| `tool.result` | `run_id`, `operation_id`, `status`, `receipt_ref` | resultado é dado, não autorização |
| `state.delta` | `run_id`, chave fechada, valor tipado | sem estado de sessão serializado no cliente |
| `interrupt.requested` | `run_id`, `confirmation_id`, `effect_class`, `diff_ref` | abre o HITL, não executa |
| `run.finished` | `run_id`, `outcome`, `cost`, `steps` | orçamento declarado no fim |

Um `kind` de evento sem projetor falha a exaustividade, do mesmo modo que um `kind` de AST sem
projetor falha `ast.exhaustive`.

### 3.3 `ModelGateway` e orçamento

```text
ModelRequest  { model_id: Pinned<ModelId>, prompt_ref: Hash, input: ClosedInput,
                budget: Budget, tools: &OperationRegistry }
ModelResponse { output: ModelOutput, usage: Usage, finish: FinishReason, trace_ref: TraceId }
Budget        { max_steps, max_input_tokens, max_output_tokens, max_cost, max_duration }
```

Regras:

- `model_id` é dado fixado; trocar de modelo é decisão no root, nunca parâmetro do chamador.
- `tools` é o registro fechado; o modelo não recebe lista construída por texto.
- `Usage` e `cost` são números; conteúdo do prompt e da resposta não vira telemetria.
- `FinishReason` é enum fechado; `budget_exhausted` é erro estruturado, não truncamento silencioso.
- O gateway não é porta de domínio por padrão: entra como adaptador do papel mundo, salvo ADR que
  prove a costura.

### 3.4 Recuperação e citação

A porta é de `vector-auy` (`VectorIndex`, `VectorQuery`, `Hit`, `VectorError`). O que o framework
acrescenta é o uso:

- `Hit` vira `Citation { source_ref, payload_ref, score, lang, retrieved_at }` — dado ranqueado,
  nunca verdade nem autorização;
- o conteúdo recuperado entra no modelo com marca de conteúdo não confiável;
- a resposta cita `source_ref`, não o texto cru;
- `why` é enum fechado (motivo do hit) e `channels` são contribuições numéricas por canal, para
  diagnóstico sem LLM.

### 3.5 Confirmação e mandate

Efeito consequente declara `effect_class` (`publicar`, `cobrar`, `enviar`, `alterar-permissao`,
`apagar`, `deploy`), `dry_run` que devolve diff nomeado e `confirmation` que devolve recibo.
`Mandate` (AP2 ou equivalente) é **dado assinado** que descreve intenção, escopo, valor e validade:
o root verifica; o destino autoriza. Mandate não substitui confirmação humana nem política de
destino.

## 4. HITL como máquina de estado

```mermaid
stateDiagram-v2
  [*] --> proposed
  proposed --> dry_run: agente propõe
  dry_run --> awaiting_confirmation: diff nomeado
  awaiting_confirmation --> confirmed: aceite humano
  awaiting_confirmation --> rejected: recusa ou prazo
  awaiting_confirmation --> expired: sem resposta no prazo
  confirmed --> applied: destino autoriza
  applied --> receipt
  rejected --> [*]
  expired --> [*]
  receipt --> [*]
```

Regras que precisam de teste:

1. **Agente não se autoconfirma.** O aceite vem de humano, por operação declarada, com identidade
   verificada e assurance exigida pelo efeito.
2. **Diff nomeado antes do aceite.** O usuário vê o que muda, em linguagem de domínio; não vê JSON
   cru nem segredo.
3. **Idempotência.** Retry com a mesma `trace.signature` devolve o mesmo recibo; não duplica efeito.
4. **Retomada.** Confirmação pendente sobrevive a restart com o mesmo `confirmation_id`; nunca
   reexecuta o efeito já aplicado.
5. **Prazo.** Expiração é estado semântico (`expiring`, `expired`) com aviso em região viva única.
6. **Acessibilidade.** Confirmação em `<dialog>` nativo com `showModal()`, foco no primeiro controle,
   erro em `aria-describedby`, alvo ≥ 24 px, contraste ≥ 4,5:1, sem depender de cor.
7. **Recusa é caminho de primeira classe.** Cancelar tem o mesmo custo de descoberta de confirmar.

## 5. Orçamento, loop e falha

O loop do agente não mora no domínio. O framework garante o que o loop não pode furar:

- `max_steps`, `max_input_tokens`, `max_output_tokens`, `max_cost` e `max_duration` são campos de
  contrato, verificáveis no envelope;
- cada passo é uma operação registrada; passo que não casa falha antes de gastar;
- erro do modelo é dado estruturado (`{code, message, reproduce, hint?, retryable?}`); `retryable`
  só em timeout e indisponibilidade declarada;
- resposta parcial declara `finish_reason`; nunca vira resposta completa;
- o mesmo pedido com a mesma semente e o mesmo fixture produz o mesmo golden em teste; provedor real
  não entra na prova determinística.

O loop é do consumidor. Se um crate próprio de agente aparecer, ele nasce `contract-only` com
`AgentSession`, `AgentEvent`, `Budget` e `Confirmation`; não nasce como SDK de provedor.

## 6. Proveniência e cadeia de confiança

| Artefato | Fixação | Onde |
|---|---|---|
| prompt de sistema | hash + versão | root / manifesto do consumidor |
| descritor de ferramenta | derivado do `MODULE.md` | `auy gen` |
| modelo | hash/commit do artefato + eval | root |
| embedding | versão + dimensão + métrica | `vector-auy` schema |
| dependência de protocolo | commit do crate (`rmcp`, AG-UI, AP2) | `Cargo.lock` + ADR |
| política de execução | selada na trilha | `log-auy` / replay |
| dataset de treino | hash + jurisdição + redação | operação declarada |

Replay lê a política **selada** na trilha; política corrente não substitui a antiga. Saída de run
nunca é promovida a memória confiável sem proposta e aceite. Redação acontece antes da primeira
projeção: nenhum prompt, documento ou saída vai para golden, `ctx` ou log sem passar pela política.

## 7. Exclusão: quem fica de fora

A pergunta muda contrato, não relatório:

| Decisão | Quem fica de fora | Resposta no contrato |
|---|---|---|
| só chat como superfície do agente | quem não digita, quem usa AT, quem prefere formulário | equivalentes em teclado, ponteiro, voz e CLI; `SemanticNode` para todo estado |
| confirmação por modal visual | quem usa leitor de tela, teclado alternativo, ampliador | `<dialog>` nativo, foco, região viva, texto com `lang` |
| resposta em um idioma | quem lê em outro | `lang`/`hreflang` na superfície; `SemanticNode.lang` obrigatório |
| confirmação por erro repetido | quem está sob carga cognitiva | diff nomeado; recusa fácil; sem punição por cancelar |
| agente só em nuvem | quem opera local/edge | porta de modelo abstrata; adaptador local é feature do mundo |
| custo por token sem teto | quem não pode arcar | orçamento declarado e erro antes do gasto |

## 8. Onde mora na família auy

| Responsabilidade | Crate | Documento |
|---|---|---|
| porta de relevância, `ns`, `Hit`, `PayloadRef`, schema | `vector-auy` | [02](../../../vector-auy/docs/design/02-integracao-ia-profunda.md) |
| identidade verificada, delegação, `Assurance`, mandate, cofre de token | `auth-auy` | [02](../../../auth-auy/docs/design/02-integracao-ia-profunda.md) |
| trilha de agente, redação, pseudônimo, custo como campo | `log-auy` | [02](../../../log-auy/docs/design/02-integracao-ia-profunda.md) |
| endpoint same-origin, SSE com orçamento, origem do manifesto | `router-auy` | [02](../../../router-auy/docs/design/02-integracao-ia-profunda.md) |
| atributos WebMCP, `SemanticNode`, sem markup de modelo | `html-auy` | [30](../../../html-auy/docs/design/30-integracao-ia-profunda.md) |
| view do agente, partials, confirmação, citação | `template-auy` | [23](../../../template-auy/docs/design/23-integracao-ia-profunda.md) |

`auy gen` projeta o registro de ferramentas; o composition root escolhe adaptadores. Nenhum crate
depende de outro fora do contrato publicado.

## 9. O que não fazer

| Anti-padrão | Custo do substituto ingênuo | Correção |
|---|---|---|
| `ai.*` no manifesto ou projeção `ai` | segunda verdade que ninguém lê no gerador | invariantes nas projeções existentes |
| segundo registro de ferramentas | descritor externo muda verbo | registro único; `dispatch.fail_loud` |
| modelo escolhe URL, shell, caminho ou credencial | SSRF, injeção, exfiltração | operação fechada; adaptador valida; destino autoriza |
| score de retrieval como autorização | vazamento entre tenants e efeito indevido | `ns` antes; destino decide |
| prompt no template ou no banco em runtime | mudança de comportamento sem diff nem hash | prompt é artefato versionado |
| evento AG-UI executa ferramenta | agente ganha verbo por texto | evento propõe; operação decide |
| agente confirma o próprio efeito | HITL de fachada | aceite humano com identidade e assurance |
| estado de sessão no prefixo CAG | cache envenenado e vazamento | prefixo estático e versionado |
| saída de modelo vira memória | envenenamento persistente | `propose`/`accept` |
| eval como relatório | nada falha quando o modelo piora | golden com modelo fixado e gate condicional |
| mandato AP2 tratado como autorização | cobrança fora de escopo | verificar no root; destino autoriza; confirmação |

## 10. Gates

Nenhum gate `agent.*`, `mcp.*`, `webmcp.*`, `rag.*` ou `ai.*` existe hoje, pelo mesmo motivo de
[`06-webmcp-e-mcp.md`](06-webmcp-e-mcp.md): não há sinal observável que os testes da operação não
cubram. Um gate só entra com linha de base, ADR ligada ao diff, população afetada e teste de
remoção. Candidatos futuros, se a medição provar:

| Candidato | Sinal | Por que ainda não |
|---|---|---|
| `agent.budget` | step/token/custo sem teto no envelope | orçamento já é campo de contrato; falta caso real |
| `agent.confirm.consequential` | efeito consequente sem `dry-run`/aceite | coberto pelo contrato da operação |
| `retrieval.tenant` | hit cruzando `ns` | coberto por `vector.tenant.isolation` |
| `mcp.registry` | ferramenta fora do registro | coberto por `dispatch.fail_loud` |
| `prompt.pinned` | prompt sem hash/commit | coberto por `manifest.valid` quando houver consumidor |

## 11. Limites honestos

- O desenho reduz autoridade indevida e superfície de confusão; **não prova** resistência a prompt
  injection, jailbreak, model stealing ou poisoning sofisticado.
- Modelo não é correto por construção: qualidade, alucinação e viés continuam dependendo de eval,
  curadoria e pessoas.
- Protocolos mudam: AG-UI, MCP, WebMCP, AP2 e UCP não são 1.0 estáveis em todos os pontos; versão é
  adaptador fixado, não contrato do núcleo.
- Mandate assinado prova origem da intenção, não legitimidade do usuário nem adequação do valor.
- Eval verde não prova uso real; amostragem com pessoas com deficiência, em outros idiomas e sob
  carga cognitiva continua obrigatória quando a fronteira muda.
- Telemetria de agente não é auditoria de conformidade; trilha selada não é assinatura legal.

## 12. Próximos comandos

```bash
# contexto do módulo que receber o primeiro projeto de agente
cargo run -p auy -- ctx module=<módulo> --brief

# verificação da família depois de qualquer contrato novo
cargo run -p auy -- verify module=<módulo> --strict

# quando houver consumidor real: projetar e comparar bytes
cargo run -p auy -- gen --check
```

Cada frente entra em ordem de dependência: primeiro `vector-auy` e `auth-auy` (dado e autoridade),
depois `router-auy` e `html-auy`/`template-auy` (superfície), por último o protocolo AG-UI/MCP no
adaptador. Nenhuma delas antes do primeiro caso de uso real.
