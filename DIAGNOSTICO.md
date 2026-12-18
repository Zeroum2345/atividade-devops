# Diagnóstico

<!-- Preencha cada seção abaixo. Não renomeie nem remova os títulos: a correção é automática
     e procura exatamente estes títulos. Comentários como este são ignorados. -->

## Agente e modelo

OpenCode, modelo Big Pickle (opencode/big-pickle).

## Trecho do log entregue ao agente

Trecho relevante do log do job `test` do primeiro run na `main` (commit `991bf00`),
executado em um runner Linux com Python 3.12.16:

```text
tests/test_descontos.py ....                                             [ 57%]
tests/test_relatorio.py .F.                                              [100%]

=================================== FAILURES ===================================
________________ test_pedido_feito_a_noite_conta_no_dia_da_loja ________________

    def test_pedido_feito_a_noite_conta_no_dia_da_loja():
        # Pedido feito às 22h30 do dia 1º de março no horário da loja.
        pedidos = [{"criado_em": instante(2026, 3, 2, 1, 30), "valor_centavos": 4990}]
>       assert vendas_por_dia(pedidos) == {"2026-03-01": 4990}
E       AssertionError: assert {'2026-03-02': 4990} == {'2026-03-01': 4990}
E         
E         Left contains 1 more item:
E         {'2026-03-02': 4990}
E         Right contains 1 more item:
E         {'2026-03-01': 4990}
E         
E         Full diff: (-: missing in left side, +: extra in left side)
E           {
E         -     '2026-03-01': 4990,
E         ?               ^
E         +     '2026-03-02': 4990,
E         ?               ^
E           }

tests/test_relatorio.py:22: AssertionError
========================= 1 failed, 6 passed in 0.04s ==========================
Error: Process completed with exit code 1.
```

## Causa apontada pelo agente

O agente apontou que `data_do_pedido`, em `loja/relatorio.py`, usava
`datetime.fromtimestamp(criado_em)` sem informar o fuso horário. Assim, a data era
calculada com o fuso local da máquina: no runner do GitHub (UTC), o timestamp
`2026-03-02 01:30 UTC` virava dia `2026-03-02`, enquanto o esperado pelo teste é
`2026-03-01`, pois às 22h30 de 1º de março no horário de Campina Grande (UTC-3)
são 01h30 de 2 de março em UTC. Localmente o código passava porque a máquina
estava em UTC-3; no CI, em UTC, falhava. O `README.md` confirma que a loja opera
no horário local de Campina Grande.

## A causa estava certa?

Sim. Verifiquei reproduzindo a conversão: com `TZ=UTC`, o código original devolve
`2026-03-02`; passando explicitamente o fuso `-03:00`, devolve `2026-03-01`.
Depois da correção, a suíte passou com `TZ=UTC`, `TZ=America/Sao_Paulo` e
`TZ=Asia/Tokyo` (7 passed em todos), mostrando que o resultado não depende do
fuso da máquina.

## Correção aplicada

Alterei somente `loja/relatorio.py`: defini
`HORARIO_DA_LOJA = timezone(timedelta(hours=-3))` (Campina Grande, UTC-3, sem
horário de verão, conforme o `README.md`) e mudei `data_do_pedido` para
`datetime.fromtimestamp(criado_em, tz=HORARIO_DA_LOJA).date().isoformat()`.
Também ordenei os imports para atender ao `ruff check .`. Não alterei nada em
`tests/` e não mudei `TZ` nem outra configuração de ambiente no workflow: a
correção está no código e funciona em qualquer máquina. A primeira proposta do
agente (offset fixo `-03:00`, sem `ZoneInfo`) foi aceita após avaliação; não
houve sugestões recusadas.
