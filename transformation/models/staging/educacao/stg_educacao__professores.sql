SELECT
    CAST(id AS BIGINT) AS professor_id,
    TRIM(nome) AS nome_professor,

    CASE UPPER(TRIM(status))
        WHEN 'A' THEN TRUE
        WHEN 'I' THEN FALSE
        ELSE NULL
    END AS ativo

FROM {{ source('educacao', 'professores') }}