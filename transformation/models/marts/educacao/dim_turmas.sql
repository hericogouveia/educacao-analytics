SELECT
    turma_id,
    nome_turma,
    nome_curso

FROM {{ ref('stg_educacao__turmas') }}