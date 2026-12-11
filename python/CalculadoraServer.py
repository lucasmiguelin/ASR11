from concurrent import futures
import logging
import sys

import grpc
import Calculadora_pb2
import Calculadora_pb2_grpc

import registro

NOME = 'Calculadora'   # nome pelo qual os clientes encontram este servico

class CalculadoraServer(Calculadora_pb2_grpc.CalculadoraServicer):

  def Somar(self, request, context):
    print('Somar', request.a, request.b)
    return Calculadora_pb2.ResultadoMsg(valor=request.a + request.b)

  def Subtrair(self, request, context):
    print('Subtrair', request.a, request.b)
    return Calculadora_pb2.ResultadoMsg(valor=request.a - request.b)

  def Multiplicar(self, request, context):
    print('Multiplicar', request.a, request.b)
    return Calculadora_pb2.ResultadoMsg(valor=request.a * request.b)

  def Dividir(self, request, context):
    print('Dividir', request.a, request.b)
    if request.b == 0:
      context.abort(grpc.StatusCode.INVALID_ARGUMENT, 'divisao por zero')
    return Calculadora_pb2.ResultadoMsg(valor=request.a / request.b)

def serve():
    ip = sys.argv[1] if len(sys.argv) > 1 else 'localhost'    # IP pelo qual os clientes alcancam esta maquina
    porta = sys.argv[2] if len(sys.argv) > 2 else '5679'

    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    Calculadora_pb2_grpc.add_CalculadoraServicer_to_server(CalculadoraServer(), server)
    server.add_insecure_port('[::]:' + porta)
    server.start()
    print('Servico', NOME, 'na porta', porta)

    registro.registrar(NOME, ip, porta)       # bind (ou rebind) no servico de nomes
    try:
      server.wait_for_termination()
    except KeyboardInterrupt:                 # Ctrl+C: remove o registro antes de sair
      registro.remover(NOME)


if __name__ == '__main__':
    logging.basicConfig()
    serve()
