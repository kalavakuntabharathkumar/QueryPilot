"""Measure whether benchmark SQL passes validation and executes."""
import json
from pathlib import Path
from querypilot.sql_guard import validate_sql
from querypilot.database import execute_select

def main():
    cases=json.loads(Path("evaluation/questions.json").read_text(encoding="utf-8")); passed=0
    for case in cases:
        try: execute_select(validate_sql(case["sql"])); ok=True
        except Exception as exc: ok=False; print(f"FAIL {case['question']}: {exc}")
        passed += int(ok)
    score=passed/len(cases) if cases else 0
    result={"passed":passed,"total":len(cases),"execution_success_rate":score}
    Path("reports").mkdir(exist_ok=True); Path("reports/benchmark.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(result)
if __name__=="__main__": main()
