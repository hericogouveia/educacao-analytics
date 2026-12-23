{% macro csat_resposta_valida(status_col, nota_col) %}

    (
        {{ status_col }} = 'concluida'
        AND {{ nota_col }} BETWEEN 1 AND 5
    )

{% endmacro %}


{% macro csat_resposta_positiva(status_col, nota_col) %}

    (
        {{ csat_resposta_valida(status_col, nota_col) }}
        AND {{ nota_col }} >= {{ var('csat_nota_minima', 4) }}
    )

{% endmacro %}