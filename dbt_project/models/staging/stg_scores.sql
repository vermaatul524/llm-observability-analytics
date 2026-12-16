select score_id, trace_id, name as score_name, value as score_value
from {{ source('raw', 'raw_scores') }}
