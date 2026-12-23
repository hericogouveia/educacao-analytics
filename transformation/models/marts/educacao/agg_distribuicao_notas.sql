SELECT
    professor_id,
    turma_id,
    CAST(DATE_TRUNC('month', data_aula) AS DATE) AS mes_aula,

    {% for nota in range(1, 6) %}

        SUM(
            CASE WHEN nota = {{ nota }}
            THEN 1 ELSE 0 END
        ) AS qtd_nota_{{ nota }},

    {% endfor %}

    COUNT(*) AS total_respostas,
    SUM(resposta_positiva) AS respostas_positivas

FROM {{ ref('fct_avaliacoes') }}

WHERE resposta_valida = 1

GROUP BY
    professor_id,
    turma_id,
    CAST(DATE_TRUNC('month', data_aula) AS DATE)