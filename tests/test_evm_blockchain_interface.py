import os
import sys
from unittest.mock import Mock

import pytest
from eth_account import Account
from hexbytes import HexBytes

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'datamgmtnode'))

from blockchain.evm_blockchain_interface import EVMBlockchainInterface


@pytest.fixture
def iface():
    # Throwaway key generated per test run; never funded, never used on a network.
    acct = Account.create()
    interface = EVMBlockchainInterface('http://127.0.0.1:1', acct.key.hex())
    interface.account = acct
    interface.w3 = Mock()
    # Use the real eth-account signer so the SignedTransaction attribute name
    # matches whatever eth-account version is installed.
    interface.w3.eth.account = Account
    interface.w3.eth.send_raw_transaction.return_value = HexBytes(b'\x12' * 32)
    return interface


def test_send_transaction_signs_and_returns_prefixed_hash(iface):
    tx = {
        'to': iface.account.address,
        'value': 0,
        'gas': 21000,
        'gasPrice': 1,
        'nonce': 0,
        'chainId': 1,
    }

    tx_hash = iface.send_transaction(tx)

    assert tx_hash == '0x' + '12' * 32
    raw = iface.w3.eth.send_raw_transaction.call_args[0][0]
    assert isinstance(raw, (bytes, bytearray))
    assert len(raw) > 0


def test_send_transaction_fills_missing_fields(iface):
    iface.w3.eth.get_transaction_count.return_value = 7
    iface.w3.eth.estimate_gas.return_value = 21000
    iface.w3.eth.gas_price = 2

    tx = {'to': iface.account.address, 'value': 0, 'chainId': 1}
    iface.send_transaction(tx)

    assert tx['nonce'] == 7
    assert tx['gas'] == 21000
    assert tx['gasPrice'] == 2
