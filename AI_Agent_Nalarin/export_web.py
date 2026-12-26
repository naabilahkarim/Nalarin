import json
from pathlib import Path
from engine import model, rules, examples, descriptions, prompts, policy
from coach import tips,guidance
data=dict(model=model,rules=rules,examples=examples,descriptions=descriptions,prompts=prompts,tips=tips,policy=policy,guidance=guidance)
Path('frontend/data.js').write_text('const db='+json.dumps(data,separators=(',',':'))+';',encoding='utf-8')
