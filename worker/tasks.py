from worker.celery_app import celery_app
from backend.db.database import SessionLocal
from backend.db.models import Submission, Result
from backend.services.analyzer import analyze_static
from backend.services.docker_runner import run_dynamic_analysis
import logging

logger = logging.getLogger(__name__)

@celery_app.task(bind=True)
def analyze_code_task(self, submission_id: str, code: str, language: str):
    db = SessionLocal()
    sub = db.query(Submission).filter(Submission.id == submission_id).first()
    if not sub:
        db.close()
        return

    sub.status = "executing"
    db.commit()

    try:
        # 1. Static Analysis
        static_analysis = analyze_static(code, language)
        
        # 2. Dynamic Execution Sandbox
        dynamic_results = run_dynamic_analysis(code, language)
        
        result = Result(
            submission_id=submission_id,
            static_time_complexity=static_analysis.get("time_complexity", "O(1)"),
            static_space_complexity=static_analysis.get("space_complexity", "O(1)"),
            optimization_suggestions=static_analysis.get("suggestions", []),
            dynamic_time_points=dynamic_results.get("points", []),
            error_message=dynamic_results.get("error")
        )
        db.add(result)
        sub.status = "completed" if not dynamic_results.get("error") else "failed"

    except Exception as e:
        logger.error(f"Error processing {submission_id}: {str(e)}")
        sub.status = "failed"
        result = Result(submission_id=submission_id, error_message=str(e))
        db.add(result)

    finally:
        db.commit()
        db.close()
