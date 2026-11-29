from fastapi import APIRouter
from app.api.routes import auth, dashboard, operations, stands, entry_guides, activity, reports, inventory, import_report, knowledge, historical, planning, intelligence, investigation, stand_events, system, pm

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
api_router.include_router(operations.router, prefix="/operations", tags=["Operations"])
api_router.include_router(stands.router, prefix="/stands", tags=["Stands"])
api_router.include_router(stand_events.router, prefix="/stand-events", tags=["Stand Campaign Events"])
api_router.include_router(entry_guides.router, prefix="/entry-guides", tags=["Entry Guides"])
api_router.include_router(activity.router, prefix="/activity", tags=["Activity Logs"])
api_router.include_router(reports.router, prefix="/reports", tags=["Reports"])
api_router.include_router(inventory.router, prefix="/inventory", tags=["Spare Life"])
api_router.include_router(import_report.router, prefix="/import-report", tags=["Import Report"])
api_router.include_router(knowledge.router, prefix="/knowledge", tags=["Knowledge / RAG"])
api_router.include_router(historical.router, prefix="/historical", tags=["Historical Reliability"])
api_router.include_router(planning.router, prefix="/planning", tags=["Planning"])
api_router.include_router(intelligence.router, prefix="/intelligence", tags=["Campaign Intelligence"])
api_router.include_router(investigation.router, prefix="/investigation", tags=["Stand Life Investigation"])
api_router.include_router(system.router, prefix="/system", tags=["System Status"])
api_router.include_router(pm.router, prefix="/pm", tags=["PM Schedule"])
from app.api.routes import runtime
api_router.include_router(runtime.router, prefix='/runtime', tags=['Mill Runtime'])

from app.api.routes import life_insights
api_router.include_router(life_insights.router, prefix="/intelligence", tags=["Campaign Life Insights"])

from app.api.routes import feedback
api_router.include_router(feedback.router, prefix="/feedback", tags=["Bugs and Suggestions"])
from app.api.routes import plant
api_router.include_router(plant.router, prefix='/plant', tags=['Plant Dependability and Value'])

from app.api.routes import line_process
api_router.include_router(line_process.router, prefix='/plant/lines', tags=['Manual Line Process'])
