ALTER POLICY "Anyone can submit a lead" ON public.leads
TO anon, authenticated
WITH CHECK (
  status = 'novo'
  AND char_length(btrim(nome)) BETWEEN 2 AND 100
  AND tipo_negocio IS NOT NULL
  AND char_length(btrim(tipo_negocio)) BETWEEN 2 AND 100
  AND investimento IS NOT NULL
  AND char_length(btrim(investimento)) BETWEEN 1 AND 50
  AND whatsapp IS NOT NULL
  AND char_length(btrim(whatsapp)) BETWEEN 10 AND 20
  AND urgencia IS NOT NULL
  AND urgencia IN (
    'Preciso resolver essa semana',
    'Nos próximos 30 dias',
    'Nos próximos 90 dias',
    'Só estou pesquisando por enquanto'
  )
);