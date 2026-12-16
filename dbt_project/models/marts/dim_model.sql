select
    row_number() over (order by model) as model_key,
    model                              as model_name,
    case when model like 'claude%' then 'Anthropic' else 'OpenAI' end as provider
from (select distinct model from {{ ref('stg_traces') }})
