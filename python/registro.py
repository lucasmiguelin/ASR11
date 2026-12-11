# Funcoes usadas pelos servidores de aplicacao para se registrar no servico de nomes
import grpc
import SimpleNamingService_pb2
import SimpleNamingService_pb2_grpc

import const

def _stub(channel):
  return SimpleNamingService_pb2_grpc.SimpleNamingServiceStub(channel)

def registrar(nome, ip, porta):
  with grpc.insecure_channel(const.NS_IPADDR+':'+const.NS_PORT) as channel:
    stub = _stub(channel)
    endereco = SimpleNamingService_pb2.AddressMsg(ipaddress=ip, portnumber=porta)
    response = stub.Bind(SimpleNamingService_pb2.BindMsg(name=nome, address=endereco))
    if response.status == 'OK':
      print('Bind:', nome, '->', ip + ':' + porta)
    else:
      # o nome ja existe (ex.: servidor reiniciado em outra maquina/porta): atualiza o endereco
      stub.Rebind(SimpleNamingService_pb2.BindMsg(name=nome, address=endereco))
      print('Rebind:', nome, '->', ip + ':' + porta)

def remover(nome):
  with grpc.insecure_channel(const.NS_IPADDR+':'+const.NS_PORT) as channel:
    response = _stub(channel).Unbind(SimpleNamingService_pb2.NameMsg(name=nome))
    print('Unbind:', nome, response.status)
