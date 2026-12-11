# gRPC-SimpleNamingService
Very simple naming service implemented in gRPC

Sistema com **dois serviços de aplicação**, um **serviço de nomes** e um **cliente**, todos em gRPC (Python).
Cada serviço roda no seu próprio processo e pode estar em outra máquina. O cliente não conhece o endereço dos
serviços: ele pergunta ao serviço de nomes.

```
             (1) bind/rebind ao iniciar, unbind ao sair
 CalculadoraServer ───────┐
 TextoServer ─────────────┼──► SimpleNamingService (porta 5678)
                          │            ▲
 client ──────────────────┼────────────┘ (2) lookup("Calculadora"), lookup("Texto")
        └─────────────────┴──► (3) requisições direto para o endereço retornado
```

## Serviços

| Serviço | Arquivo | Porta padrão | Operações |
|---------|---------|--------------|-----------|
| Serviço de nomes | `python/SimpleNamingService.py` | 5678 | `Bind`, `Lookup`, `Unbind`, `Rebind` |
| Calculadora | `python/CalculadoraServer.py` | 5679 | `Somar`, `Subtrair`, `Multiplicar`, `Dividir` |
| Texto | `python/TextoServer.py` | 5680 | `Maiusculas`, `Inverter`, `ContarPalavras` |

Os contratos estão em `protos/` (`SimpleNamingService.proto`, `Calculadora.proto`, `Texto.proto`).

### Serviço de nomes

- **bind(nome, endereço)**: registra um nome. Se o nome já existir, devolve `NOK`.
- **lookup(nome)**: devolve o IP e a porta registrados, ou endereço vazio se o nome não existir.
- **unbind(nome)**: remove o registro (`NOK` se o nome não existir).
- **rebind(nome, endereço)**: troca o endereço de um nome já registrado (ou cria o registro, se não existir).

Os registros ficam num dicionário em memória, protegido por um lock, porque o servidor gRPC atende requisições
em várias threads.

### Como os serviços usam o serviço de nomes

Ao iniciar, cada servidor de aplicação faz **bind** do seu nome (`Calculadora` ou `Texto`) com o seu endereço.
Se o nome já estiver registrado (por exemplo, o servidor caiu sem remover o registro e voltou em outra máquina ou
porta), ele faz **rebind** para atualizar o endereço. Ao ser encerrado com Ctrl+C, faz **unbind**.
Essa lógica está em `python/registro.py`.

O cliente (`python/client.py`) faz **lookup** de cada nome e então envia as requisições diretamente ao endereço
retornado.

## Pré-requisitos

```
pip install grpcio grpcio-tools
```

O código gerado (`*_pb2.py` e `*_pb2_grpc.py`) já está na pasta `python/`. Para gerar de novo (ao alterar um
`.proto`, ou se aparecer erro de versão do gRPC/protobuf):

```
cd python
python3 -m grpc_tools.protoc -I../protos --python_out=. --grpc_python_out=. ../protos/*.proto
```

## Como executar

O endereço do serviço de nomes fica em `python/const.py` e pode ser trocado pelas variáveis de ambiente
`NS_IPADDR` e `NS_PORT`. Cada servidor recebe o **IP pelo qual os clientes o alcançam** e a porta.

Em máquinas diferentes (troque os IPs pelos das suas máquinas):

```
# máquina A: serviço de nomes
python3 SimpleNamingService.py

# máquina B: calculadora
NS_IPADDR=<IP da máquina A> python3 CalculadoraServer.py <IP da máquina B> 5679

# máquina C: texto
NS_IPADDR=<IP da máquina A> python3 TextoServer.py <IP da máquina C> 5680

# qualquer máquina: cliente
NS_IPADDR=<IP da máquina A> python3 client.py
```

Numa máquina só, use `NS_IPADDR=127.0.0.1` em todos os comandos e `127.0.0.1` como IP dos servidores.

### Saída do cliente

```
Lookup Calculadora -> 127.0.0.1:5679
  10 + 5 = 15.0
  10 - 5 = 5.0
  10 * 5 = 50.0
  10 / 4 = 2.5
  1 / 0  -> erro: divisao por zero
Lookup Texto -> 127.0.0.1:5680
  Maiusculas    : SERVICO DE NOMES COM GRPC
  Inverter      : CPRg moc semon ed ocivres
  ContarPalavras: 5
```

### Testes realizados

| Situação | Resultado |
|----------|-----------|
| Cliente executado antes de os serviços subirem | `Lookup ... -> nao encontrado`, sem erro |
| Calculadora e Texto ativos | cliente descobre os dois e todas as chamadas funcionam |
| Calculadora derrubada (`kill -9`, sem unbind) e reiniciada na porta 5681 | `Bind` recusado (`NOK`) → `Rebind`; o cliente passa a usar a porta 5681 |
| Texto encerrado com Ctrl+C | `Unbind`; o lookup de `Texto` passa a retornar "não encontrado" |
| `testNS.py` (teste original do serviço de nomes) | bind, lookup, rebind, unbind e lookup final corretos |
