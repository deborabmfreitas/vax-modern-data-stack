-- Conferir a quantidade de registros carregados por ano.
-- O resultado deve conter os anos esperados e contagens compatíveis com a fonte.
SELECT
    dados ->> 'D3C' AS ano,
    COUNT(*) AS quantidade
FROM raw.api_sidra_populacao
GROUP BY 1
ORDER BY 1;

-- Conferir duplicidades por município e ano.
-- Resultado esperado: nenhuma linha.
SELECT
    dados ->> 'D1C' AS codigo_municipio,
    dados ->> 'D3C' AS ano,
    COUNT(*) AS quantidade
FROM raw.api_sidra_populacao
GROUP BY 1, 2
HAVING COUNT(*) > 1;
