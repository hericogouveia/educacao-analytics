WITH avaliacoes AS (

    SELECT *
    FROM {{ ref('stg_educacao__avaliacoes') }}

),

aulas AS (

    SELECT *
    FROM {{ ref('stg_educacao__aulas') }}

)

SELECT
    av.avaliacao_id,
    av.aula_id,
    au.professor_id,
    au.turma_id,
    au.data_aula,
    av.nota,
    av.status_avaliacao,
    av.data_resposta,
    av.loaded_at,

    CASE
        WHEN {{ csat_resposta_valida('av.status_avaliacao', 'av.nota') }}
        THEN 1
        ELSE 0
    END AS resposta_valida,

    CASE
        WHEN {{ csat_resposta_positiva('av.status_avaliacao', 'av.nota') }}
        THEN 1
        ELSE 0
    END AS resposta_positiva

FROM avaliacoes av

LEFT JOIN aulas au
    ON av.aula_id = au.aula_id