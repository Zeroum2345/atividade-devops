"""Relatórios de vendas da loja."""

from collections import defaultdict
from datetime import datetime, timedelta, timezone

# Campina Grande opera em UTC-3 (sem horário de verão), conforme o README.
HORARIO_DA_LOJA = timezone(timedelta(hours=-3))


def data_do_pedido(criado_em: int) -> str:
    """Devolve a data (AAAA-MM-DD) em que o pedido entra no relatório.

    `criado_em` é o instante do pedido em segundos desde a época Unix,
    como gravado pelo sistema de pagamentos. A data é calculada no horário
    da loja, não no fuso da máquina que executa o código.
    """
    return datetime.fromtimestamp(criado_em, tz=HORARIO_DA_LOJA).date().isoformat()


def vendas_por_dia(pedidos: list[dict]) -> dict[str, int]:
    """Soma o valor dos pedidos (em centavos) por dia, em ordem de data."""
    totais: dict[str, int] = defaultdict(int)
    for pedido in pedidos:
        totais[data_do_pedido(pedido["criado_em"])] += pedido["valor_centavos"]
    return dict(sorted(totais.items()))
