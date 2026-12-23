SELECT
    CAST(id AS BIGINT) AS avaliacao_id,
    CAST(aula_id AS BIGINT) AS aula_id,
    CAST(nota AS INTEGER) AS nota,

    CASE UPPER(TRIM(status))
        WHEN 'C' THEN 'concluida'
        WHEN 'P' THEN 'pendente'
        ELSE 'desconhecido'
    END AS status_avaliacao,

    CAST(data_resposta AS DATE) AS data_resposta,
    loaded_at

FROM {{ source('educacao', 'avaliacoes') }}