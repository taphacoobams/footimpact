"""
API routes for the FootImpact application.
"""
from fastapi import APIRouter

from app.api import groups, standings, matches, qualification, discipline, json_data, dashboard

api_router = APIRouter()

api_router.include_router(groups.router, prefix="/groups", tags=["groups"])
api_router.include_router(standings.router, prefix="/standings", tags=["standings"])
api_router.include_router(matches.router, prefix="/matches", tags=["matches"])
api_router.include_router(qualification.router, prefix="/qualification", tags=["qualification"])
api_router.include_router(discipline.router, prefix="/discipline", tags=["discipline"])
api_router.include_router(json_data.router, prefix="", tags=["json_data"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
