SELECT
    professor_id,
    nome_professor,
    ativo

FROM {{ ref('stg_educacao__professores') }}