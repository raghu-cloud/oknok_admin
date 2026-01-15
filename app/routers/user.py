from fastapi import APIRouter
from app.db.models import Report,Agency 
router = APIRouter()

from tortoise.functions import Count
@router.get('/get_data')
async def get_data():
    data=await Agency.annotate(count=Count('id')).group_by('status').values('status', 'count')
    return data


@router.get('/report')
async def report():
    data=await Report.annotate(count=Count('id')).group_by('reason').values('reason', 'count')
    

    
    return data


