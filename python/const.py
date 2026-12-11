import os

# Endereco do servico de nomes. Pode ser trocado sem editar o codigo, ex.:
#   NS_IPADDR=127.0.0.1 python3 client.py
NS_IPADDR = os.environ.get('NS_IPADDR', '34.203.80.210')
NS_PORT = os.environ.get('NS_PORT', '5678')
