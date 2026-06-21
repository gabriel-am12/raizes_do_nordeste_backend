# Raízes do Nordeste API

API desenvolvida para o Projeto multidisciplinar Back-End da UNINTER.

O projeto simula parte da operação de uma rede de lanchonetes(Raizes do Nordeste), permitindo autenticação de usuários, gerenciamento de unidades, controle de produtos e estoque, realização de pedidos em diferentes canais de atendimento e processamento de pagamento mock.

## Tecnologias utilizadas

- Python 3.10
- FastAPI
- SQLAlchemy
- SQLite
- JWT (JSON Web Token)
- Swagger/OpenAPI

---

## Funcionalidades implementadas

- Cadastro de usuários
- Autenticação com JWT
- Controle de acesso por perfil (ADMIN e CLIENT)
- Cadastro e consulta de unidades
- Cadastro, consulta, atualização e inativação de produtos
- Controle de estoque por unidade
- Criação de pedidos com itens, valores e status
- Registro do canal de origem do pedido (APP, TOTEM, BALCAO, PICKUP e WEB)
- Consulta e filtragem de pedidos por canal
- Pagamento mock
- Registro de pagamentos
- Atualização automática do status do pedido após pagamento
- Atualização manual do status do pedido
- Cancelamento de pedidos
- Validação de estoque antes da criação do pedido

---

## Estrutura do projeto

- api - Responsável pela comunicação com os da aplicação
- application - Serviços utilizados na aplicação, como o JWT
- domain - Entidades e representação dos dados
- infrastructure - Configurações de infraestrutura, principalmente banco de dados
- ***

## Configuração do ambiente

Clone o repositório:

```bash
git clone
```

Acesse a pasta do projeto:

```bash
cd raizes-backend
```

Crie o ambiente virtual:

```bash
python -m venv venv
```

Ative o ambiente virtual no Windows:

```bash
venv\Scripts\activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

---

## Variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
SECRET_KEY=raizes-do-nordeste-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

---

## Executando a aplicação

Inicie o servidor:

```bash
uvicorn app.main:app --reload
```

Após iniciar a aplicação, a API ficará disponível em:

```text
http://127.0.0.1:8000
```

---

## Documentação Swagger

A documentação dos endpoints pode ser acessada em:

```text
http://127.0.0.1:8000/docs
```

---

## Banco de dados

O projeto utiliza SQLite para persistência dos dados. O arquivo `raizes.db` é criado automaticamente quando a aplicação é iniciada pela primeira vez e as tabelas são geradas automaticamente pelo SQLAlchemy durante a inicialização.

---

## Fluxo principal da aplicação

Abaixo está um fluxo básico para testar a API após iniciar o servidor.

Antes de executar as rotas protegidas, clique em **Authorize** no Swagger e informe o token retornado no login.

### 1. Criar usuário administrador

```http
POST /users/
```

```json
{
  "name": "Admin",
  "email": "admin@email.com",
  "password": "123456",
  "role": "ADMIN"
}
```

### 2. Fazer login

```http
POST /auth/login
```

```json
{
  "email": "admin@email.com",
  "password": "123456"
}
```

Copie o valor de `access_token` e autorize no Swagger usando:

```text
Bearer SEU_TOKEN_AQUI
```

### 3. Criar unidade

```http
POST /units/
```

```json
{
  "name": "Unidade Mossoró Centro",
  "address": "Av Principal, 100",
  "city": "Mossoró"
}
```

### 4. Criar produto

```http
POST /products/
```

```json
{
  "name": "Rapadura",
  "description": "Rapadura artesanal",
  "price": 12.5,
  "category": "Regionais"
}
```

### 5. Adicionar estoque

```http
POST /stock/entry
```

```json
{
  "product_id": 1,
  "unit_id": 1,
  "quantity": 100
}
```

### 6. Criar pedido

```http
POST /orders/
```

```json
{
  "client_id": 1,
  "unit_id": 1,
  "channel": "APP",
  "items": [
    {
      "product_id": 1,
      "quantity": 2
    }
  ]
}
```

### 7. Realizar pagamento mock

```http
POST /payments/1
```

Se o valor do pedido for até `100`, o pagamento será aprovado e o pedido mudará para `PAID`.

### 8. Consultar pedidos

```http
GET /orders/
```

Para filtrar por canal:

```http
GET /orders?channel=APP
```

### 9. Consultar estoque atualizado

```http
GET /stock/
```

Depois da criação do pedido, a quantidade do produto no estoque da unidade deve ser reduzida.

---

# Coleção Postman e Plano de Testes

A coleção Postman utilizada para validação da API está disponível em:

```text
docs/postman/raizes-do-nordeste-api.postman_collection.json
```

Para reproduzir os testes, recomenda-se executar as requisições na ordem abaixo.

## Variáveis da Collection

A collection utiliza as seguintes variáveis:

```text
base_url
admin_token
client_token
```

Exemplo:

```text
base_url = http://127.0.0.1:8000
```

Os tokens são preenchidos automaticamente após a execução das requisições de login.

---

## Ordem de Execução dos Testes

Os testes estão marcados em ordem de execução do T01 -> T20, eles devem ser feitos sequencialmente.

---

## Perfis de acesso

### ADMIN

Possui acesso às funcionalidades administrativas do sistema:

- Gerenciar produtos
- Gerenciar unidades
- Gerenciar estoque
- Consultar pedidos
- Atualizar status dos pedidos

### CLIENT

Possui acesso às funcionalidades operacionais:

- Consultar produtos
- Realizar pedidos
- Consultar pedidos
- Realizar pagamento mock

---

## Multicanalidade

O sistema registra o canal de origem de cada pedido, permitindo rastrear o fluxo de atendimento da rede.

Canais disponíveis:

- APP
- TOTEM
- BALCAO
- PICKUP
- WEB

Exemplo de filtro por canal:

```http
GET /orders?channel=APP
```

---

## Regras de negócio implementadas

### Controle de estoque

- Não é permitido criar pedidos para produtos sem estoque disponível.
- O estoque é reduzido automaticamente após a criação do pedido.
- Cada unidade possui seu próprio controle de estoque.

### Pagamento mock

O projeto não utiliza integração com serviços reais de pagamento. Mas sim um mock para simulação

- Pedidos com valor até R$ 100,00 são aprovados.
- Pedidos com valor acima de R$ 100,00 são recusados.

### Status dos pedidos

Fluxo principal:

```text
WAITING_PAYMENT
        ↓
      PAID
```

Fluxo alternativo:

```text
WAITING_PAYMENT
        ↓
PAYMENT_REFUSED
```

Também é possível atualizar o status do pedido manualmente conforme o andamento da operação.

---

## Autor

Gabriel

Projeto acadêmico - UNINTER
