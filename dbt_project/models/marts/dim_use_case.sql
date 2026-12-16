select row_number() over (order by use_case) as use_case_key, use_case as use_case_name
from (select distinct use_case from {{ ref('stg_traces') }})
