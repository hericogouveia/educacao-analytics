SELECT
    avaliacao_id,
    status_avaliacao,
    nota,
    resposta_valida,
    resposta_positiva

FROM {{ ref('fct_avaliacoes') }}

WHERE resposta_positiva > resposta_valida

    OR (
        status_avaliacao = 'concluida'
        AND nota IS NULL
    )

    OR (
        status_avaliacao = 'pendente'
        AND (
            nota IS NOT NULL
            OR resposta_valida <> 0
            OR resposta_positiva <> 0
        )
    )