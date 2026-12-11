from concurrent import futures
import logging
import threading

import grpc
import SimpleNamingService_pb2
import SimpleNamingService_pb2_grpc

import const

nameDB = {}                 # nome -> (ip, porta). Replace with a proper database for persistence
lock = threading.Lock()     # o servidor atende requisicoes em varias threads

class SimpleNamingServer(SimpleNamingService_pb2_grpc.SimpleNamingServiceServicer):

  def Bind(self, request, context):
    with lock:
      if request.name in nameDB:          # nome ja registrado: use Rebind para trocar o endereco
        print('Bind   ', request.name, '-> NOK (ja existe)')
        return SimpleNamingService_pb2.StatusMsg(status='NOK')
      nameDB[request.name] = (request.address.ipaddress, request.address.portnumber)
    print('Bind   ', request.name, '->', request.address.ipaddress + ':' + request.address.portnumber)
    return SimpleNamingService_pb2.StatusMsg(status='OK')

  def Lookup(self, request, context):
    with lock:
      reg = nameDB.get(request.name)
    print('Lookup ', request.name, '->', reg)
    if reg is None:
      return SimpleNamingService_pb2.AddressMsg(ipaddress='', portnumber='')
    return SimpleNamingService_pb2.AddressMsg(ipaddress=reg[0], portnumber=reg[1])

  def Rebind(self, request, context):
    with lock:                            # atualiza o endereco (ou cria, se o nome nao existir)
      nameDB[request.name] = (request.address.ipaddress, request.address.portnumber)
    print('Rebind ', request.name, '->', request.address.ipaddress + ':' + request.address.portnumber)
    return SimpleNamingService_pb2.StatusMsg(status='OK')

  def Unbind(self, request, context):
    with lock:
      if request.name not in nameDB:
        print('Unbind ', request.name, '-> NOK (nao existe)')
        return SimpleNamingService_pb2.StatusMsg(status='NOK')
      del nameDB[request.name]
    print('Unbind ', request.name)
    return SimpleNamingService_pb2.StatusMsg(status='OK')

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    SimpleNamingService_pb2_grpc.add_SimpleNamingServiceServicer_to_server(
      SimpleNamingServer(), server)
    server.add_insecure_port('[::]:'+const.NS_PORT)
    server.start()
    print('Servico de nomes na porta', const.NS_PORT)
    server.wait_for_termination()


if __name__ == '__main__':
    logging.basicConfig()
    serve()
