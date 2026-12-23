SELECT
    CAST(id AS BIGINT) AS aula_id,
    CAST(professor_id AS BIGINT) AS professor_id,
    CAST(turma_id AS BIGINT) AS turma_id,
    CAST(data_aula AS DATE) AS data_aula

FROM {{ source('educacao', 'aulas') }}