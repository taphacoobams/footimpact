"""
Pydantic schemas for the FootImpact application.
"""
from app.schemas.group import Group, GroupCreate, GroupUpdate, GroupInDB, GroupWithTeams
from app.schemas.team import Team, TeamCreate, TeamUpdate, TeamInDB
from app.schemas.match import Match, MatchCreate, MatchUpdate, MatchInDB, MatchWithTeams, MatchStatus, MatchSimulation
from app.schemas.standing import Standing, StandingCreate, StandingUpdate, StandingInDB, StandingWithTeam
from app.schemas.discipline import Discipline, DisciplineCreate, DisciplineUpdate, DisciplineInDB, DisciplineWithTeam
from app.schemas.rule import Rule, RuleCreate, RuleUpdate, RuleInDB
