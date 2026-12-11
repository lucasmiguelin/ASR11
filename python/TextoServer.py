from concurrent import futures
import logging
import sys

import grpc
import Texto_pb2
import Texto_pb2_grpc

import registro

NOME = 'Texto'   # nome pelo qual os clientes encontram este servico

class TextoServer(Texto_pb2_grpc.TextoServicer):

  def Maiusculas(self, request, context):
    print('Maiusculas', request.texto)
    return Texto_pb2.TextoMsg(texto=request.texto.upper())

  def Inverter(self, request, context):
    print('Inverter', request.texto)
    return Texto_pb2.TextoMsg(texto=request.texto[::-1])

  def ContarPalavras(self, request, context):
    print('ContarPalavras', request.texto)
    return Texto_pb2.ContagemMsg(quantidade=len(request.texto.split()))

def serve():
    ip = sys.argv[1] if len(sys.argv) > 1 else 'localhost'    # IP pelo qual os clientes alcancam esta maquina
    porta = sys.argv[2] if len(sys.argv) > 2 else '5680'

    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    Texto_pb2_grpc.add_TextoServicer_to_server(TextoServer(), server)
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
