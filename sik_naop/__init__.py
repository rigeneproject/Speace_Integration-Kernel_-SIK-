"""SIK-NAOP v0.1: node activation and operation protocol (docs/agents/ACTIVATION.md).

Outside ``sik/`` on purpose: it imports no gate and no transport, opens no
connection and mints nothing. It turns functions that a node's documentary
record already assigns into dated tasks, and checks what comes back.
"""
