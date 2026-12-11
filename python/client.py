import logging

import grpc
import SimpleNamingService_pb2
import SimpleNamingService_pb2_grpc
import Calculadora_pb2
import Calculadora_pb2_grpc
import Texto_pb2
import Texto_pb2_grpc

import const

def lookup(nome):
    """Pergunta ao servico de nomes o endereco (ip:porta) de um servico."""
    with grpc.insecure_channel(const.NS_IPADDR+':'+const.NS_PORT) as channel:
        stub = SimpleNamingService_pb2_grpc.SimpleNamingServiceStub(channel)
        response = stub.Lookup(SimpleNamingService_pb2.NameMsg(name=nome))
    if not response.ipaddress:
        print('Lookup', nome, '-> nao encontrado')
        return None
    endereco = response.ipaddress + ':' + response.portnumber
    print('Lookup', nome, '->', endereco)
    return endereco

def usa_calculadora(endereco):
    with grpc.insecure_channel(endereco) as channel:
        calc = Calculadora_pb2_grpc.CalculadoraStub(channel)
        print('  10 + 5 =', calc.Somar(Calculadora_pb2.NumerosMsg(a=10, b=5)).valor)
        print('  10 - 5 =', calc.Subtrair(Calculadora_pb2.NumerosMsg(a=10, b=5)).valor)
        print('  10 * 5 =', calc.Multiplicar(Calculadora_pb2.NumerosMsg(a=10, b=5)).valor)
        print('  10 / 4 =', calc.Dividir(Calculadora_pb2.NumerosMsg(a=10, b=4)).valor)
        try:
            calc.Dividir(Calculadora_pb2.NumerosMsg(a=1, b=0))
        except grpc.RpcError as e:
            print('  1 / 0  -> erro:', e.details())

def usa_texto(endereco):
    with grpc.insecure_channel(endereco) as channel:
        texto = Texto_pb2_grpc.TextoStub(channel)
        frase = 'servico de nomes com gRPC'
        print('  Maiusculas    :', texto.Maiusculas(Texto_pb2.TextoMsg(texto=frase)).texto)
        print('  Inverter      :', texto.Inverter(Texto_pb2.TextoMsg(texto=frase)).texto)
        print('  ContarPalavras:', texto.ContarPalavras(Texto_pb2.TextoMsg(texto=frase)).quantidade)

def run():
    endereco = lookup('Calculadora')     # 1) descobre onde esta o servico
    if endereco:
        usa_calculadora(endereco)        # 2) faz as requisicoes diretamente ao servidor

    endereco = lookup('Texto')
    if endereco:
        usa_texto(endereco)

if __name__ == '__main__':
    logging.basicConfig()
    run()
