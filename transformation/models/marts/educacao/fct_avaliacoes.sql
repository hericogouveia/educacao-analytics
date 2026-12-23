{{ config(
    materialized='incremental',
    incremental_strategy='merge',
    unique_key='avaliacao_id'
) }}

SELECT
    avaliacao_id,
    aula_id,
    professor_id,
    turma_id,
    data_aula,
    nota,
    status_avaliacao,
    data_resposta,
    resposta_valida,
    resposta_positiva,
    loaded_at

FROM {{ ref('int_avaliacoes__enriquecidas') }}

{% if is_incremental() %}

    WHERE loaded_at >= (
        SELECT COALESCE(
            MAX(loaded_at),
            CAST('1900-01-01 00:00:00+00' AS TIMESTAMPTZ)
        )
        FROM {{ this }}
    )

{% endif %}