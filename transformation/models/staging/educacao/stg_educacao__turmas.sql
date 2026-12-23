SELECT
    CAST(id AS BIGINT) AS turma_id,
    TRIM(nome) AS nome_turma,
    TRIM(curso) AS nome_curso

FROM {{ source('educacao', 'turmas') }}