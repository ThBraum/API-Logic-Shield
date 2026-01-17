
# API Logic Shield Lab

## Descrição (extremamente detalhada)
O **API Logic Shield Lab** é um laboratório local, gratuito e totalmente containerizado que simula vulnerabilidades lógicas de negócio em uma API FastAPI. O objetivo é demonstrar, de forma prática e reproduzível, como falhas de **Mass Assignment** e **IDOR (Insecure Direct Object Reference)** podem ser exploradas por um atacante e como essas falhas podem ser prevenidas com **modelos DTO restritivos**, **validação de ownership** e **testes de segurança automatizados**.

Este repositório foi pensado como peça de portfólio DevSecOps: ele mostra uma API simples com dados em memória, um fluxo de ataque controlado, medidas de correção e uma suíte de testes que “quebra” quando a API está vulnerável e “passa” após o hardening. O laboratório é 100% reproduzível com Docker Compose.

## O que o app faz (passo a passo)
### Dados iniciais
Na inicialização do app, um banco **SQLite em memória** é criado com:
- **Usuários**: `alice` (id=1) e `bob` (id=2), ambos com `role=user`.
- **Invoices**: `invoice 1` pertence a `alice` e `invoice 2` pertence a `bob`.

### Endpoint 1: `PUT /profile/{user_id}`
Este endpoint permite atualizar dados do perfil de um usuário. No laboratório, ele recebe um JSON com campos livres, representando o cenário de risco. O cliente também envia o header `X-User-Id`, simulando o usuário autenticado (mock de autenticação).

### Endpoint 2: `GET /invoice/{invoice_id}`
Este endpoint retorna dados de uma fatura específica com base no `invoice_id`. Ele também usa o header `X-User-Id` para representar o usuário autenticado.

## Attack Flow (fluxo técnico detalhado)
### 1) Mass Assignment
1. O atacante autentica como usuário comum (`X-User-Id: 1`).
2. Ele envia `PUT /profile/1` com payload contendo campos sensíveis (ex.: `{"role": "admin"}`).
3. A API, sem DTO restritivo, atualiza o modelo diretamente com todos os campos recebidos.
4. Resultado: o usuário ganha privilégios administrativos indevidamente.

### 2) IDOR
1. O atacante autentica como usuário comum (`X-User-Id: 1`).
2. Ele acessa `GET /invoice/2`, que pertence a outro usuário (`bob`).
3. A API não valida ownership e retorna o objeto inteiro.
4. Resultado: dados financeiros de terceiros são expostos.

## Defensive Strategy (correções técnicas)
### 1) Schema Validation (DTO)
**Objetivo:** impedir Mass Assignment ao aceitar somente campos permitidos.

**Estratégia:** o DTO `UserUpdate` deve expor **apenas campos seguros** (por exemplo, `username`). Qualquer tentativa de atualizar `role` é ignorada no parsing do payload.

### 2) Ownership Validation (IDOR)
**Objetivo:** garantir que o recurso acessado pertence ao usuário autenticado.

**Estratégia:** antes de retornar o invoice, validar `invoice.user_id == X-User-Id`. Se não pertencer, retornar `403 Forbidden`.

## Automação de Segurança (Pytest)
A suíte `tests/test_security.py` valida automaticamente:
- **Mass Assignment bloqueado**: o campo `role` não deve ser alterado.
- **IDOR bloqueado**: acesso a invoice de outro usuário deve retornar `403` ou `404`.

Esses testes falham quando a API está vulnerável e passam quando as correções estão aplicadas.

## Como executar
### Subir a API com Docker
```bash
docker-compose up --build
```

### Rodar os testes localmente
```bash
pytest -q
```

## Diagrama Mermaid (IDOR)
```mermaid
sequenceDiagram
    participant U as Usuario
    participant A as API
    participant D as Database

    U->>A: GET /invoice/2 (X-User-Id: 1)
    A->>D: SELECT * FROM invoices WHERE id=2
    D-->>A: invoice(user_id=2)
    A-->>U: 403 Forbidden (ownership inválido)
```

## Defensive Strategy
### Schema Validation (DTO)
Use um DTO com campos permitidos e ignore propriedades sensíveis:

```python
# schemas/user.py (corrigido)
class UserUpdate(BaseModel):
    username: Optional[str] = None
    # role removido do DTO para impedir Mass Assignment
```

No serviço de atualização, aplique apenas campos permitidos.

### Ownership Validation (IDOR)
Valide se o invoice pertence ao usuário autenticado:

```python
# routes/invoice.py (corrigido)
if invoice.user_id != x_user_id:
    raise HTTPException(status_code=403, detail="Forbidden")
```

## How to Run
```bash
docker-compose up --build
```

## Teste Automatizado (Pytest)
A suíte em `tests/test_security.py` falha enquanto a API estiver vulnerável e passa após aplicar as correções acima.

```bash
pytest -q
```

## Diagrama Mermaid (IDOR)
```mermaid
sequenceDiagram
    participant U as Usuario
    participant A as API
    participant D as Database

    U->>A: GET /invoice/2 (X-User-Id: 1)
    A->>D: SELECT * FROM invoices WHERE id=2
    D-->>A: invoice(user_id=2)
    A-->>U: 200 OK (dados expostos)
```
