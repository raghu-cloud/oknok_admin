from typing import Type

from fastapi import APIRouter, Depends, Path
from jinja2 import TemplateNotFound
from starlette.requests import Request
from starlette.responses import RedirectResponse
from starlette.status import HTTP_303_SEE_OTHER
from app.db.models import ( Agency,QR,User)
import requests
import googlemaps
import re
from tortoise import Model
from tortoise.fields import ManyToManyRelation
from tortoise.transactions import in_transaction

from ...fastapi_admin.depends import (
    admin_log_create,
    admin_log_delete,
    admin_log_update,
    create_checker,
    delete_checker,
    get_model,
    get_model_resource,
    get_resources,
    read_checker,
    update_checker,
)
from ...fastapi_admin.resources import Model as ModelResource
from ...fastapi_admin.resources import render_values
from ...fastapi_admin.responses import redirect
from ...fastapi_admin.template import templates
from tortoise.exceptions import IntegrityError
from ...fastapi_admin.providers.permission import PermissionProvider

router = APIRouter()



@router.get("/{resource}/list", dependencies=[Depends(read_checker)])
async def list_view(
    request: Request,
    model: Model = Depends(get_model),
    resources=Depends(get_resources),
    model_resource: ModelResource = Depends(get_model_resource),
    resource: str = Path(...),
    page_size: int = 10,
    page_num: int = 1,
):
    fields_label = model_resource.get_fields_label()
    fields = model_resource.get_fields()
    if resource == "agency":
        qs = model.all().prefetch_related('city', 'admin','qr').order_by('id',)

    elif resource=="report":
        qs = model.all().prefetch_related('reported_by','posted_by').order_by('id',)

    else:
        qs = model.all().order_by('id',)
    
    
    params, qs = await model_resource.resolve_query_params(
        request, dict(request.query_params), qs
    )
    filters = await model_resource.get_filters(request, params)
    total = await qs.count()
    if page_size:
        qs = qs.limit(page_size)
    else:
        page_size = model_resource.page_size
    qs = qs.offset((page_num - 1) * page_size)

    if resource == "agency":
         
         objects = await qs
         
         values = [
         {
             "id": obj.id,
             "name": obj.name,
             "handle": obj.handle,
               "category":obj.category,
            #  "hashtags": ', '.join(obj.hashtags) if obj.hashtags else None,
              "ok": ', '.join(obj.ok) if obj.ok else None,
               "nok": ', '.join(obj.nok) if obj.nok else None,
                "qr_id":obj.qr.qr_code if obj.qr else None,
                "city_id": obj.city.name if obj.city else None,
              
"location":obj.location,
"latitude":obj.latitude,
"longitude":obj.longitude,
"locality_name":obj.locality_name,
             "phones": obj.phones,
         
             "emails": obj.emails,
             "logo_url": obj.logo_url,
             "logo_thumbnail_url": obj.logo_thumbnail_url,
            
            
             "status": obj.status,
           
         }
         for obj in objects
        ]
    elif resource=="report":
        objects = await qs
        values = [
         {
             "id": obj.id,
             "reported_on": obj.reported_on,
             "post_id":obj.post_id,
             "reason": obj.reason,
             "posted_by_id":obj.posted_by.username if obj.posted_by else None,
             "reported_by_id":obj.reported_by.username if obj.reported_by else None,
             "status": obj.status,
         }
         for obj in objects
        ]
    elif resource=="admin":
        objects = await qs
        values = [
         {
             "id": obj.id,
             "username": obj.username,
             "user_type":obj.user_type,
             "status": obj.status,
             "created_at": obj.created_at,
             
         }
         for obj in objects
        ]

    else:
        values = await qs.values()
       

    (
        rendered_values,
        row_attributes,
        column_attributes,
        cell_attributes,
    ) = await render_values(request, model_resource, fields, values)
    context = {
        "request": request,
        "resources": resources,
        "fields_label": fields_label,
        "fields": fields,
        "values": values,
        "rendered_values": rendered_values,
        "row_attributes": row_attributes,
        "column_attributes": column_attributes,
        "cell_attributes": cell_attributes,
        "filters": filters,
        "query": request.query_params,
        "resource": resource,
        "model_resource": model_resource,
        "resource_label": model_resource.label,
        "page_size": page_size,
        "page_num": page_num,
        "total": total,
        "from": page_size * (page_num - 1) + 1,
        "to": page_size * page_num,
        "page_title": model_resource.page_title,
        "page_pre_title": model_resource.page_pre_title,
    }
    try:
        return templates.TemplateResponse(
            f"{resource}/list.html",
            context=context,
        )
    except TemplateNotFound:
        return templates.TemplateResponse(
            "list.html",
            context=context,
        )


@router.post(
    "/{resource}/update/{pk}",
    dependencies=[Depends(admin_log_update), Depends(update_checker)],
)
async def update(
    request: Request,
    resource: str = Path(...),
    pk: str = Path(...),
    model_resource: ModelResource = Depends(get_model_resource),
    resources=Depends(get_resources),
    model: Type[Model] = Depends(get_model),
):
    diction = {"professional_services": [
    {
        "type": "ok",
        "hashtag": "Credible_Management",
        "description": "The management is very good and unbiased."
    },
    {
        "type": "ok",
        "hashtag": "Respect_for_People",
        "description": "Everyone here treats each other with great respect."
    },
    {
        "type": "ok",
        "hashtag": "Fairness_at_the_Workplace",
        "description": "The workplace practices are fair and just for everyone."
    },
    {
        "type": "ok",
        "hashtag": "Camaraderie_between_People",
        "description": "There is a strong sense of camaraderie among everyone."
    },
    {
        "type": "ok",
        "hashtag": "Proud_Feeling",
        "description": "Working here gives me a strong sense of pride."
    },
    {
        "type": "nok",
        "hashtag": "Distrust_with_Management",
        "description": "There is a significant lack of trust in the management."
    },
    {
        "type": "nok",
        "hashtag": "Disrespect",
        "description": "People here often show disrespect towards each other."
    },
    {
        "type": "nok",
        "hashtag": "Unfair_Treatment",
        "description": "Unfair treatment is a common issue in this workplace."
    },
    {
        "type": "nok",
        "hashtag": "No_Teamwork",
        "description": "The team here is not supportive and doesn't help."
    },
    {
        "type": "nok",
        "hashtag": "Not_Encouraging",
        "description": "The environment here is not encouraging or motivating."
    }
]
,
    "restaurant": [
        {
            "type": "ok",
            "hashtag": "good_staffs",
            "description": "the staffs at the store were friendly"
        },
        {
            "type": "ok",
            "hashtag": "quick_billing",
            "description": "the billing was very fast"
        },
        {
            "type": "ok",
            "hashtag": "clean_store",
            "description": "the stores were maintained very well"
        },
        {
            "type": "ok",
            "hashtag": "organised_items",
            "description": "the items were organised well"
        },
        {
            "type": "ok",
            "hashtag": "great_offers",
            "description": "the store has good discount offers"
        },
        {
            "type": "nok",
            "hashtag": "slow_billing",
            "description": "the payment machine was not working"
        },
        {
            "type": "nok",
            "hashtag": "dirty_store",
            "description": "the store floors were not clean"
        },
        {
            "type": "nok",
            "hashtag": "rude_staff",
            "description": "the staffs were not at all helpful"
        },
        {
            "type": "nok",
            "hashtag": "item_shortage",
            "description": "many household items were unavailable"
        },
        {
            "type": "nok",
            "hashtag": "high_price",
            "description": "the items were priced higher than MRP"
        }
    ],
    "grocery":[{
            "type": "ok",
            "hashtag": "fresh_produce",
            "description": "the produce was fresh"
        },
        {
            "type": "ok",
            "hashtag": "wide_selection",
            "description": "the store had a wide selection of products"
        },
        {
            "type": "ok",
            "hashtag": "helpful_staff",
            "description": "the staff were very helpful"
        },
        {
            "type": "ok",
            "hashtag": "good_pricing",
            "description": "the prices were reasonable"
        },
        {
            "type": "ok",
            "hashtag": "neat_layout",
            "description": "the store had a neat layout"
        },
        {
            "type": "nok",
            "hashtag": "stale_produce",
            "description": "the produce was stale"
        },
        {
            "type": "nok",
            "hashtag": "limited_items",
            "description": "the store had a limited selection of items"
        },
        {
            "type": "nok",
            "hashtag": "unfriendly_staff",
            "description": "the staff were unfriendly"
        },
        {
            "type": "nok",
            "hashtag": "overpriced",
            "description": "the products were overpriced"
        },
        {
            "type": "nok",
            "hashtag": "cluttered_aisles",
            "description": "the aisles were cluttered"
        }],
        "clothing": [
        {
            "type": "ok",
            "hashtag": "stylish_clothes",
            "description": "the clothes were stylish"
        },
        {
            "type": "ok",
            "hashtag": "good_discounts",
            "description": "the store had good discounts"
        },
        {
            "type": "ok",
            "hashtag": "organized_racks",
            "description": "the racks were well organized"
        },
        {
            "type": "ok",
            "hashtag": "friendly_staff",
            "description": "the staff were friendly"
        },
        {
            "type": "ok",
            "hashtag": "clean_fitting_rooms",
            "description": "the fitting rooms were clean"
        },
        {
            "type": "nok",
            "hashtag": "poor_quality",
            "description": "the clothes were of poor quality"
        },
        {
            "type": "nok",
            "hashtag": "no_discounts",
            "description": "the store had no discounts"
        },
        {
            "type": "nok",
            "hashtag": "messy_racks",
            "description": "the racks were messy"
        },
        {
            "type": "nok",
            "hashtag": "unhelpful_staff",
            "description": "the staff were unhelpful"
        },
        {
            "type": "nok",
            "hashtag": "dirty_fitting_rooms",
            "description": "the fitting rooms were dirty"
        }
    ],"electronics": [
        {
            "type": "ok",
            "hashtag": "knowledgeable_staff",
            "description": "the staff were knowledgeable about the products"
        },
        {
            "type": "ok",
            "hashtag": "latest_models",
            "description": "the store had the latest models"
        },
        {
            "type": "ok",
            "hashtag": "good_warranty",
            "description": "the store offered good warranty deals"
        },
        {
            "type": "ok",
            "hashtag": "competitive_prices",
            "description": "the prices were competitive"
        },
        {
            "type": "ok",
            "hashtag": "clean_display",
            "description": "the displays were clean and well-maintained"
        },
        {
            "type": "nok",
            "hashtag": "untrained_staff",
            "description": "the staff were untrained"
        },
        {
            "type": "nok",
            "hashtag": "outdated_models",
            "description": "the store had outdated models"
        },
        {
            "type": "nok",
            "hashtag": "poor_warranty",
            "description": "the warranty deals were poor"
        },
        {
            "type": "nok",
            "hashtag": "high_prices",
            "description": "the prices were too high"
        },
        {
            "type": "nok",
            "hashtag": "dirty_display",
            "description": "the displays were dirty"
        }
    ],"bookstore": [
        {
            "type": "ok",
            "hashtag": "wide_genre_selection",
            "description": "the store had a wide selection of genres"
        },
        {
            "type": "ok",
            "hashtag": "quiet_atmosphere",
            "description": "the atmosphere was quiet"
        },
        {
            "type": "ok",
            "hashtag": "helpful_recommendations",
            "description": "the staff gave helpful recommendations"
        },
        {
            "type": "ok",
            "hashtag": "comfortable_seating",
            "description": "the store had comfortable seating"
        },
        {
            "type": "ok",
            "hashtag": "well_organized",
            "description": "the books were well organized"
        },
        {
            "type": "nok",
            "hashtag": "limited_genre_selection",
            "description": "the store had a limited selection of genres"
        },
        {
            "type": "nok",
            "hashtag": "noisy",
            "description": "the atmosphere was noisy"
        },
        {
            "type": "nok",
            "hashtag": "unhelpful_staff",
            "description": "the staff were unhelpful"
        },
        {
            "type": "nok",
            "hashtag": "uncomfortable_seating",
            "description": "the seating was uncomfortable"
        },
        {
            "type": "nok",
            "hashtag": "disorganized_books",
            "description": "the books were disorganized"
        }
    ],

}
    inputs = await model_resource.get_inputs(request)
    print("in",inputs)
    try:
        form = await request.form()
        data, m2m_data = await model_resource.resolve_data(request, form)
        print("DATA",data)
        
        if resource == "agency":
            agency=await Agency.get(id=pk)
            if 'hashtags' in data:
                data['hashtags'] = [tag.strip() for tag in data['hashtags'].split(",")]
            data['ok'] = [tag.strip() for tag in data['ok'].split(",")]
            data['nok'] = [tag.strip() for tag in data['nok'].split(",")]
            if 'category' in data:
                print("ghfhgf",data['category'])
            print("SDF")
            data['hashtag_description1']=diction[data['category'].value]
            print("Sdf",data)

        
            
            agency.hashtags=data['ok'].copy()
            for nok in data['nok']:
                agency.hashtags.append(nok)
            await agency.save()
            print(agency.hashtags)
            # Check if there is a second part in the split
            if len(data['qr_id'].split(',')) > 1:
                
                qr=await QR.get_or_none(id=data['qr_id'].split(',')[1])

                qr.assigned=False
                qr.active=False
                await qr.save()
                qr=await QR.get(id=data['qr_id'].split(',')[0])

                qr.assigned=True
                qr.active=True
                if data['status'].value=='deleted':
                    qr.active=False
                else:
                    qr.active=True
                await qr.save()
                

                data['qr_id']=data['qr_id'].split(',')[0]
            else:
                qr=await QR.get(id=data['qr_id'])
                qr.assigned=True
                qr.active=True
                if data['status'].value=='deleted':
                    qr.active=False
                else:
                    qr.active=True
                await qr.save()
            print("data",data)
            
            

            if 'city' in data:
                data['city_id'] = data.pop('city')
            if 'admin' in data:
                data['admin_id'] = data.pop('admin')
        print("sdf",data)
        async with in_transaction() as conn:
            obj = (
                await model.filter(pk=pk)
                .using_db(conn)
                .select_for_update()
                .get()
                .prefetch_related(*model_resource.get_m2m_field())
            )
            await obj.update_from_dict(data).save(using_db=conn)
            for k, items in m2m_data.items():
                m2m_obj = getattr(obj, k)
                await m2m_obj.clear()
                if items:
                    await m2m_obj.add(*items)
            obj = (
                await model.filter(pk=pk)
                .using_db(conn)
                .get()
                .prefetch_related(*model_resource.get_m2m_field())
            )
            if resource == "agency":
                obj.hashtags = ', '.join(obj.hashtags) if obj.hashtags else None
                obj.ok=', '.join(obj.ok) if obj.ok else None
                obj.nok=', '.join(obj.nok) if obj.nok else None
        inputs = await model_resource.get_inputs(request, obj)
        if "save" in form.keys():
        
        
            context = {
                "request": request,
                "resources": resources,
                "resource_label": model_resource.label,
                "success_message": "Data saved successfully",
                "resource": resource,
                "model_resource": model_resource,
                "inputs": inputs,
                "pk": pk,
                "page_title": model_resource.page_title,
                "page_pre_title": model_resource.page_pre_title,
            }
            
      
            try:
                return templates.TemplateResponse(
                    f"{resource}/update.html",
                    context=context,
                )
            except TemplateNotFound:
                return templates.TemplateResponse(
                    "update.html",
                    context=context,
                )
        return redirect(request, "list_view", resource=resource)
    except IntegrityError as e:
        obj
        async with in_transaction() as conn:
            obj = (
                await model.filter(pk=pk)
                .using_db(conn)
                .select_for_update()
                .get()
                .prefetch_related(*model_resource.get_m2m_field())
            )
        inputs = await model_resource.get_inputs(request, obj)
        print(inputs)
        # Handle your specific exception, e.g., validation error
        error="Duplicate key value violates unique constraint"
        print("++++++++++==========error============+++++++")
        print(e)
        print("++++++++++======================+++++++")
        error_message = e
        # context = {
        #     "request": request,
        #     "error_message": error_message,
        #     "resource_label": model_resource.label,
        #     "resource": resource,
        #     "inputs": inputs,
        #     "model_resource": model_resource,
        #     "page_title": model_resource.page_title,
        #     "page_pre_title": model_resource.page_pre_title,
        # }
        context = {
                "request": request,
                "resources": resources,
                "resource_label": model_resource.label,
               "error_message": error_message,
                "resource": resource,
                "model_resource": model_resource,
                "inputs": inputs,
                "pk": pk,
                "page_title": model_resource.page_title,
                "page_pre_title": model_resource.page_pre_title,
            }
        try:
                return templates.TemplateResponse(
                    f"{resource}/update.html",
                    context=context,
                )
        except TemplateNotFound:
            return templates.TemplateResponse(
                "update.html",
                context=context,
            )

        
    except Exception as e:
        # Handle other generic exceptions
        async with in_transaction() as conn:
            obj = (
                    await model.filter(pk=pk)
                    .using_db(conn)
                    .select_for_update()
                    .get()
                    .prefetch_related(*model_resource.get_m2m_field())
                )
        inputs = await model_resource.get_inputs(request, obj)
        error_message = f"An error occurred {e}"
        context = {
                "request": request,
                "resources": resources,
                "resource_label": model_resource.label,
               "error_message": error_message,
                "resource": resource,
                "model_resource": model_resource,
                "inputs": inputs,
                "pk": pk,
                "page_title": model_resource.page_title,
                "page_pre_title": model_resource.page_pre_title,
            }
        try:
                return templates.TemplateResponse(
                    f"{resource}/update.html",
                    context=context,
                )
        except TemplateNotFound:
            return templates.TemplateResponse(
                "update.html",
                context=context,
            )
    return redirect(request, "list_view", resource=resource)

   
    

from ...fastapi_admin.depends import update_checker
@router.get("/{resource}/update/{pk}", dependencies=[Depends(read_checker)])
async def update_view(
    request: Request,
    resource: str = Path(...),
    pk: str = Path(...),
    model_resource: ModelResource = Depends(get_model_resource),
    resources=Depends(get_resources),
    model: Type[Model] = Depends(get_model),
):
    obj = await model.get(pk=pk).prefetch_related(*model_resource.get_m2m_field())
    if resource == "agency":
        obj.hashtags = ', '.join(obj.hashtags) if obj.hashtags else None
        obj.ok=', '.join(obj.ok) if obj.ok else None
        obj.nok=', '.join(obj.nok) if obj.nok else None
    
    
    # elif resource == "report":
    #     return RedirectResponse(
    #     url=(f'/admin/{resource}/list'), status_code=HTTP_303_SEE_OTHER
    # )
    inputs = await model_resource.get_inputs(request,obj)
    print("inputs",inputs)
   
    context = {
        "request": request,
        "resources": resources,
        "resource_label": model_resource.label,
        
        "resource": resource,
        "inputs": inputs,
        "pk": pk,
        "model_resource": model_resource,
        "page_title": model_resource.page_title,
        "page_pre_title": model_resource.page_pre_title,
    }
    try:
        return templates.TemplateResponse(
            f"{resource}/update.html",
            context=context,
        )
    except TemplateNotFound:
        return templates.TemplateResponse(
            "update.html",
            context=context,
        )
@router.get("/get_hashtag/{key}")
async def hash(request:Request,key:str
            
    
     ):
    print(key)
    diction = {"professional_services": [
    {
        "type": "ok",
        "hashtag": "Credible_Management",
        "description": "The management is very good and unbiased."
    },
    {
        "type": "ok",
        "hashtag": "Respect_for_People",
        "description": "Everyone here treats each other with great respect."
    },
    {
        "type": "ok",
        "hashtag": "Fairness_at_the_Workplace",
        "description": "The workplace practices are fair and just for everyone."
    },
    {
        "type": "ok",
        "hashtag": "Camaraderie_between_People",
        "description": "There is a strong sense of camaraderie among everyone."
    },
    {
        "type": "ok",
        "hashtag": "Proud_Feeling",
        "description": "Working here gives me a strong sense of pride."
    },
    {
        "type": "nok",
        "hashtag": "Distrust_with_Management",
        "description": "There is a significant lack of trust in the management."
    },
    {
        "type": "nok",
        "hashtag": "Disrespect",
        "description": "People here often show disrespect towards each other."
    },
    {
        "type": "nok",
        "hashtag": "Unfair_Treatment",
        "description": "Unfair treatment is a common issue in this workplace."
    },
    {
        "type": "nok",
        "hashtag": "No_Teamwork",
        "description": "The team here is not supportive and doesn't help."
    },
    {
        "type": "nok",
        "hashtag": "Not_Encouraging",
        "description": "The environment here is not encouraging or motivating."
    }
]
,
        
    "restaurant": [
        {
            "type": "ok",
            "hashtag": "good_staffs",
            "description": "the staffs at the store were friendly"
        },
        {
            "type": "ok",
            "hashtag": "quick_billing",
            "description": "the billing was very fast"
        },
        {
            "type": "ok",
            "hashtag": "clean_store",
            "description": "the stores were maintained very well"
        },
        {
            "type": "ok",
            "hashtag": "organised_items",
            "description": "the items were organised well"
        },
        {
            "type": "ok",
            "hashtag": "great_offers",
            "description": "the store has good discount offers"
        },
        {
            "type": "nok",
            "hashtag": "slow_billing",
            "description": "the payment machine was not working"
        },
        {
            "type": "nok",
            "hashtag": "dirty_store",
            "description": "the store floors were not clean"
        },
        {
            "type": "nok",
            "hashtag": "rude_staff",
            "description": "the staffs were not at all helpful"
        },
        {
            "type": "nok",
            "hashtag": "item_shortage",
            "description": "many household items were unavailable"
        },
        {
            "type": "nok",
            "hashtag": "high_price",
            "description": "the items were priced higher than MRP"
        }
    ],
    "grocery":[{
            "type": "ok",
            "hashtag": "fresh_produce",
            "description": "the produce was fresh"
        },
        {
            "type": "ok",
            "hashtag": "wide_selection",
            "description": "the store had a wide selection of products"
        },
        {
            "type": "ok",
            "hashtag": "helpful_staff",
            "description": "the staff were very helpful"
        },
        {
            "type": "ok",
            "hashtag": "good_pricing",
            "description": "the prices were reasonable"
        },
        {
            "type": "ok",
            "hashtag": "neat_layout",
            "description": "the store had a neat layout"
        },
        {
            "type": "nok",
            "hashtag": "stale_produce",
            "description": "the produce was stale"
        },
        {
            "type": "nok",
            "hashtag": "limited_items",
            "description": "the store had a limited selection of items"
        },
        {
            "type": "nok",
            "hashtag": "unfriendly_staff",
            "description": "the staff were unfriendly"
        },
        {
            "type": "nok",
            "hashtag": "overpriced",
            "description": "the products were overpriced"
        },
        {
            "type": "nok",
            "hashtag": "cluttered_aisles",
            "description": "the aisles were cluttered"
        }],
        "clothing": [
        {
            "type": "ok",
            "hashtag": "stylish_clothes",
            "description": "the clothes were stylish"
        },
        {
            "type": "ok",
            "hashtag": "good_discounts",
            "description": "the store had good discounts"
        },
        {
            "type": "ok",
            "hashtag": "organized_racks",
            "description": "the racks were well organized"
        },
        {
            "type": "ok",
            "hashtag": "friendly_staff",
            "description": "the staff were friendly"
        },
        {
            "type": "ok",
            "hashtag": "clean_fitting_rooms",
            "description": "the fitting rooms were clean"
        },
        {
            "type": "nok",
            "hashtag": "poor_quality",
            "description": "the clothes were of poor quality"
        },
        {
            "type": "nok",
            "hashtag": "no_discounts",
            "description": "the store had no discounts"
        },
        {
            "type": "nok",
            "hashtag": "messy_racks",
            "description": "the racks were messy"
        },
        {
            "type": "nok",
            "hashtag": "unhelpful_staff",
            "description": "the staff were unhelpful"
        },
        {
            "type": "nok",
            "hashtag": "dirty_fitting_rooms",
            "description": "the fitting rooms were dirty"
        }
    ],"electronics": [
        {
            "type": "ok",
            "hashtag": "knowledgeable_staff",
            "description": "the staff were knowledgeable about the products"
        },
        {
            "type": "ok",
            "hashtag": "latest_models",
            "description": "the store had the latest models"
        },
        {
            "type": "ok",
            "hashtag": "good_warranty",
            "description": "the store offered good warranty deals"
        },
        {
            "type": "ok",
            "hashtag": "competitive_prices",
            "description": "the prices were competitive"
        },
        {
            "type": "ok",
            "hashtag": "clean_display",
            "description": "the displays were clean and well-maintained"
        },
        {
            "type": "nok",
            "hashtag": "untrained_staff",
            "description": "the staff were untrained"
        },
        {
            "type": "nok",
            "hashtag": "outdated_models",
            "description": "the store had outdated models"
        },
        {
            "type": "nok",
            "hashtag": "poor_warranty",
            "description": "the warranty deals were poor"
        },
        {
            "type": "nok",
            "hashtag": "high_prices",
            "description": "the prices were too high"
        },
        {
            "type": "nok",
            "hashtag": "dirty_display",
            "description": "the displays were dirty"
        }
    ],"bookstore": [
        {
            "type": "ok",
            "hashtag": "wide_genre_selection",
            "description": "the store had a wide selection of genres"
        },
        {
            "type": "ok",
            "hashtag": "quiet_atmosphere",
            "description": "the atmosphere was quiet"
        },
        {
            "type": "ok",
            "hashtag": "helpful_recommendations",
            "description": "the staff gave helpful recommendations"
        },
        {
            "type": "ok",
            "hashtag": "comfortable_seating",
            "description": "the store had comfortable seating"
        },
        {
            "type": "ok",
            "hashtag": "well_organized",
            "description": "the books were well organized"
        },
        {
            "type": "nok",
            "hashtag": "limited_genre_selection",
            "description": "the store had a limited selection of genres"
        },
        {
            "type": "nok",
            "hashtag": "noisy",
            "description": "the atmosphere was noisy"
        },
        {
            "type": "nok",
            "hashtag": "unhelpful_staff",
            "description": "the staff were unhelpful"
        },
        {
            "type": "nok",
            "hashtag": "uncomfortable_seating",
            "description": "the seating was uncomfortable"
        },
        {
            "type": "nok",
            "hashtag": "disorganized_books",
            "description": "the books were disorganized"
        }
    ]

}
    ok_hashtags = ['#'+entry["hashtag"] for entry in diction[key.lower()] if entry["type"] == "ok"]
    nok_hashtags = ['#'+entry["hashtag"] for entry in diction[key.lower()] if entry["type"] == "nok"]

    print(key.lower())
    print(diction[key.lower()])
    return ok_hashtags,nok_hashtags
    
    


@router.get("/{resource}/create", dependencies=[Depends(create_checker)])
async def create_view(
    request: Request,
    resource: str = Path(...),
    resources=Depends(get_resources),
    model_resource: ModelResource = Depends(get_model_resource),
):
    
    if resource == "report":
        return RedirectResponse(
        url=(f'/admin/{resource}/list'), status_code=HTTP_303_SEE_OTHER
    )
    inputs = await model_resource.get_inputs(request)
    # agency=await Agency.all().order_by('-id').first()
    
    # print(inputs[9])
    # print(inputs[11])

    context = {
        "request": request,
        "resources": resources,
        "resource_label": model_resource.label,
        "resource": resource,
        "inputs": inputs,
        "model_resource": model_resource,
        "page_title": model_resource.page_title,
        "page_pre_title": model_resource.page_pre_title,
    }
    try:
        return templates.TemplateResponse(
            f"{resource}/create.html",
            context=context,
        )
    except TemplateNotFound:
        return templates.TemplateResponse(
            "create.html",
            context=context,
        )
    

@router.get("/dir_user_login")
async def dir_user_login(request: Request,latitude: str, longitude: str):
    gmaps = googlemaps.Client(key="AIzaSyBK5fPKycyPfl28agWMIhrnbnOB_1UeF8o")
   
    country, state, city, pincode, locality, locality_2 = 0, 0, 0, 0, 0, 0
    reverse_geocode_result = gmaps.reverse_geocode((latitude, longitude))
    print(reverse_geocode_result[0])
    for i in reverse_geocode_result[0]["address_components"]:
        if "sublocality_level_1" in i["types"]:
            locality_name = i["long_name"]
        
        if "route" in i["types"]:
            locality_name=i["long_name"]
        

        
    return locality_name
    
@router.get("/location/{url}")
async def la(request:Request,url:str=None):
    short_url='https://maps.app.goo.gl/'
    short_url=short_url+url
    response = requests.head(short_url, allow_redirects=True)
    url=response.url
    print(url)
    coordinates_match = re.search(r'@(-?\d+\.\d+),(-?\d+\.\d+)', url)
    if coordinates_match:
        latitude, longitude = coordinates_match.groups()
    else:
        latitude, longitude = None, None
    if latitude==None:
    

# Find latitude and longitude in the URL
        start_index = url.find("/search/") + len("/search/")  # Find the start index of the coordinates
        end_index = url.find("?entry=")  # Find the end index of the coordinates

        if start_index != -1 and end_index != -1:  # Check if both indices are found
            coordinates = url[start_index:end_index]  # Extract the substring containing coordinates
            latitude, longitude = coordinates.split(",")  # Split the coordinates into latitude and longitude
        
            
        

        # if lat_lon_match:
        #     latitude, longitude = lat_lon_match.group(1), lat_lon_match.group(2)
        # else:
        #     latitude, longitude = None, None
        # numbers_match = re.search(r'/search/(\d+),(\d+)', url)

        # if numbers_match:
        #     latitude, longitude = numbers_match.groups()
        # else:
        #     latitude, longitude = None, None
    print(latitude,longitude)
    gmaps = googlemaps.Client(key="AIzaSyBK5fPKycyPfl28agWMIhrnbnOB_1UeF8o")
   
    country, state, city, pincode, locality, locality_2 ,locality_name= '', '', '', '', '', '',''
    reverse_geocode_result = gmaps.reverse_geocode((float(latitude),float (longitude)))
    print(reverse_geocode_result[0])
    for i in reverse_geocode_result[0]["address_components"]:
        if "sublocality_level_1" in i["types"]:
            locality_name = i["long_name"]
        
        if "route" in i["types"]:
            locality_name=i["long_name"]
        

        
        if "sublocality_level_2" in i["types"]:
            locality_2 = i["long_name"]
        if "locality" in i["types"]:
            city_name = i["long_name"]

        if "administrative_area_level_1" in i["types"]:
            state = i["long_name"]
        if "country" in i["types"]:
            country = i["long_name"]
        if "postal_code" in i["types"]:
            pincode = i["long_name"]
    
    # Regular expression to find the address in the URL
    # address=locality_2+' '+locality_name+' '+city_name+' '+state+' '+country+' '+pincode
    # address_match = re.search(r'/maps/place/(.*?)/@', url)
    # if address_match:
    #     address1 = address_match.group(1).replace('+', ' ')
    # else:
    #     address1 = None
    # address=address1+address
    
    return locality_name,latitude,longitude





@router.post(
    "/{resource}/create",
    dependencies=[Depends(admin_log_create), Depends(create_checker)],
)
async def create(
    request: Request,
    resource: str = Path(...),
    resources=Depends(get_resources),
    model_resource: ModelResource = Depends(get_model_resource),
    model: Type[Model] = Depends(get_model),
):
    diction = {
        "professional_services": [
    {
        "type": "ok",
        "hashtag": "Credible_Management",
        "description": "The management is very good and unbiased."
    },
    {
        "type": "ok",
        "hashtag": "Respect_for_People",
        "description": "Everyone here treats each other with great respect."
    },
    {
        "type": "ok",
        "hashtag": "Fairness_at_the_Workplace",
        "description": "The workplace practices are fair and just for everyone."
    },
    {
        "type": "ok",
        "hashtag": "Camaraderie_between_People",
        "description": "There is a strong sense of camaraderie among everyone."
    },
    {
        "type": "ok",
        "hashtag": "Proud_Feeling",
        "description": "Working here gives me a strong sense of pride."
    },
    {
        "type": "nok",
        "hashtag": "Distrust_with_Management",
        "description": "There is a significant lack of trust in the management."
    },
    {
        "type": "nok",
        "hashtag": "Disrespect",
        "description": "People here often show disrespect towards each other."
    },
    {
        "type": "nok",
        "hashtag": "Unfair_Treatment",
        "description": "Unfair treatment is a common issue in this workplace."
    },
    {
        "type": "nok",
        "hashtag": "No_Teamwork",
        "description": "The team here is not supportive and doesn't help."
    },
    {
        "type": "nok",
        "hashtag": "Not_Encouraging",
        "description": "The environment here is not encouraging or motivating."
    }
]
,
    "restaurant": [
        {
            "type": "ok",
            "hashtag": "good_staffs",
            "description": "the staffs at the store were friendly"
        },
        {
            "type": "ok",
            "hashtag": "quick_billing",
            "description": "the billing was very fast"
        },
        {
            "type": "ok",
            "hashtag": "clean_store",
            "description": "the stores were maintained very well"
        },
        {
            "type": "ok",
            "hashtag": "organised_items",
            "description": "the items were organised well"
        },
        {
            "type": "ok",
            "hashtag": "great_offers",
            "description": "the store has good discount offers"
        },
        {
            "type": "nok",
            "hashtag": "slow_billing",
            "description": "the payment machine was not working"
        },
        {
            "type": "nok",
            "hashtag": "dirty_store",
            "description": "the store floors were not clean"
        },
        {
            "type": "nok",
            "hashtag": "rude_staff",
            "description": "the staffs were not at all helpful"
        },
        {
            "type": "nok",
            "hashtag": "item_shortage",
            "description": "many household items were unavailable"
        },
        {
            "type": "nok",
            "hashtag": "high_price",
            "description": "the items were priced higher than MRP"
        }
    ],
    "grocery":[{
            "type": "ok",
            "hashtag": "fresh_produce",
            "description": "the produce was fresh"
        },
        {
            "type": "ok",
            "hashtag": "wide_selection",
            "description": "the store had a wide selection of products"
        },
        {
            "type": "ok",
            "hashtag": "helpful_staff",
            "description": "the staff were very helpful"
        },
        {
            "type": "ok",
            "hashtag": "good_pricing",
            "description": "the prices were reasonable"
        },
        {
            "type": "ok",
            "hashtag": "neat_layout",
            "description": "the store had a neat layout"
        },
        {
            "type": "nok",
            "hashtag": "stale_produce",
            "description": "the produce was stale"
        },
        {
            "type": "nok",
            "hashtag": "limited_items",
            "description": "the store had a limited selection of items"
        },
        {
            "type": "nok",
            "hashtag": "unfriendly_staff",
            "description": "the staff were unfriendly"
        },
        {
            "type": "nok",
            "hashtag": "overpriced",
            "description": "the products were overpriced"
        },
        {
            "type": "nok",
            "hashtag": "cluttered_aisles",
            "description": "the aisles were cluttered"
        }],
        "clothing": [
        {
            "type": "ok",
            "hashtag": "stylish_clothes",
            "description": "the clothes were stylish"
        },
        {
            "type": "ok",
            "hashtag": "good_discounts",
            "description": "the store had good discounts"
        },
        {
            "type": "ok",
            "hashtag": "organized_racks",
            "description": "the racks were well organized"
        },
        {
            "type": "ok",
            "hashtag": "friendly_staff",
            "description": "the staff were friendly"
        },
        {
            "type": "ok",
            "hashtag": "clean_fitting_rooms",
            "description": "the fitting rooms were clean"
        },
        {
            "type": "nok",
            "hashtag": "poor_quality",
            "description": "the clothes were of poor quality"
        },
        {
            "type": "nok",
            "hashtag": "no_discounts",
            "description": "the store had no discounts"
        },
        {
            "type": "nok",
            "hashtag": "messy_racks",
            "description": "the racks were messy"
        },
        {
            "type": "nok",
            "hashtag": "unhelpful_staff",
            "description": "the staff were unhelpful"
        },
        {
            "type": "nok",
            "hashtag": "dirty_fitting_rooms",
            "description": "the fitting rooms were dirty"
        }
    ],"professional_services": [
    {
        "type": "ok",
        "hashtag": "Credible_Management",
        "description": "The management is very good and unbiased."
    },
    {
        "type": "ok",
        "hashtag": "Respect_for_People",
        "description": "Everyone here treats each other with great respect."
    },
    {
        "type": "ok",
        "hashtag": "Fairness_at_the_Workplace",
        "description": "The workplace practices are fair and just for everyone."
    },
    {
        "type": "ok",
        "hashtag": "Camaraderie_between_People",
        "description": "There is a strong sense of camaraderie among everyone."
    },
    {
        "type": "ok",
        "hashtag": "Proud_Feeling",
        "description": "Working here gives me a strong sense of pride."
    },
    {
        "type": "nok",
        "hashtag": "Distrust_with_Management",
        "description": "There is a significant lack of trust in the management."
    },
    {
        "type": "nok",
        "hashtag": "Disrespect",
        "description": "People here often show disrespect towards each other."
    },
    {
        "type": "nok",
        "hashtag": "Unfair_Treatment",
        "description": "Unfair treatment is a common issue in this workplace."
    },
    {
        "type": "nok",
        "hashtag": "No_Teamwork",
        "description": "The team here is not supportive and doesn't help."
    },
    {
        "type": "nok",
        "hashtag": "Not_Encouraging",
        "description": "The environment here is not encouraging or motivating."
    }
]
,"electronics": [
        {
            "type": "ok",
            "hashtag": "knowledgeable_staff",
            "description": "the staff were knowledgeable about the products"
        },
        {
            "type": "ok",
            "hashtag": "latest_models",
            "description": "the store had the latest models"
        },
        {
            "type": "ok",
            "hashtag": "good_warranty",
            "description": "the store offered good warranty deals"
        },
        {
            "type": "ok",
            "hashtag": "competitive_prices",
            "description": "the prices were competitive"
        },
        {
            "type": "ok",
            "hashtag": "clean_display",
            "description": "the displays were clean and well-maintained"
        },
        {
            "type": "nok",
            "hashtag": "untrained_staff",
            "description": "the staff were untrained"
        },
        {
            "type": "nok",
            "hashtag": "outdated_models",
            "description": "the store had outdated models"
        },
        {
            "type": "nok",
            "hashtag": "poor_warranty",
            "description": "the warranty deals were poor"
        },
        {
            "type": "nok",
            "hashtag": "high_prices",
            "description": "the prices were too high"
        },
        {
            "type": "nok",
            "hashtag": "dirty_display",
            "description": "the displays were dirty"
        }
    ],"bookstore": [
        {
            "type": "ok",
            "hashtag": "wide_genre_selection",
            "description": "the store had a wide selection of genres"
        },
        {
            "type": "ok",
            "hashtag": "quiet_atmosphere",
            "description": "the atmosphere was quiet"
        },
        {
            "type": "ok",
            "hashtag": "helpful_recommendations",
            "description": "the staff gave helpful recommendations"
        },
        {
            "type": "ok",
            "hashtag": "comfortable_seating",
            "description": "the store had comfortable seating"
        },
        {
            "type": "ok",
            "hashtag": "well_organized",
            "description": "the books were well organized"
        },
        {
            "type": "nok",
            "hashtag": "limited_genre_selection",
            "description": "the store had a limited selection of genres"
        },
        {
            "type": "nok",
            "hashtag": "noisy",
            "description": "the atmosphere was noisy"
        },
        {
            "type": "nok",
            "hashtag": "unhelpful_staff",
            "description": "the staff were unhelpful"
        },
        {
            "type": "nok",
            "hashtag": "uncomfortable_seating",
            "description": "the seating was uncomfortable"
        },
        {
            "type": "nok",
            "hashtag": "disorganized_books",
            "description": "the books were disorganized"
        }
    ]

}
    

    try:
        inputs = await model_resource.get_inputs(request)
        print(inputs)
        agency=await Agency.all().order_by('-id').first()
        
        form = await request.form()
        data, m2m_data = await model_resource.resolve_data(request, form)
        print(data)
        if resource == "agency":
            if agency:
                data['id']=agency.id+1
            else:
                data['id']=1
            if 'hashtags' in data:
                data['hashtags'] = [tag.strip() for tag in data['hashtags'].split(",")]
            data['ok'] = [tag.strip() for tag in data['ok'].split(",")]
            data['nok'] = [tag.strip() for tag in data['nok'].split(",")]
            print(data['category'].value)
            user = await User.filter(usr_type='agency').first()
            if not user:
                # Create a default agency user if none exists
                user = await User.create(

                    usr_type="agency"
                  
                    ,phone='8888888888',
                    email='default_agency@gmail.com',
                    password='default_agency_password',
                    profile_completed=True
                )
            data['admin_id']=user.id
            
            data['hashtag_description1']=diction[data['category'].value]
            data['hashtags']=(data['ok']).copy()
            data['hashtags'].extend(data['nok'])
            qr=await QR.get(id=data['qr_id'])
            qr.assigned=True
            qr.active=True
            if data['status'].value=='deleted':
                qr.active=False
            else:
                qr.active=True
            await qr.save()
            


            


        
        print("data",data)
        async with in_transaction() as conn:
            obj = await model.create(**data, using_db=conn)
            request.state.pk = obj.pk
            for k, items in m2m_data.items():
                m2m_obj = getattr(obj, k)  # type:ManyToManyRelation
                await m2m_obj.add(*items, using_db=conn)
        if "save" in form.keys():
            return redirect(request, "list_view", resource=resource)
        context = {
            "request": request,
            "resources": resources,
            'success_message': 'Data saved successfully',
            "resource_label": model_resource.label,
            "resource": resource,
            "inputs": inputs,
            "model_resource": model_resource,
            "page_title": model_resource.page_title,
            "page_pre_title": model_resource.page_pre_title,
        }
    except IntegrityError as e:
        # Handle your specific exception, e.g., validation error
        error="Duplicate key value violates unique constraint"
        print("++++++++++==========error============+++++++")
        print(e)
        print("++++++++++======================+++++++")
        error_message = e
        context = {
            "request": request,
            "error_message": error_message,
            "resource_label": model_resource.label,
            "resource": resource,
            "inputs": inputs,
            "model_resource": model_resource,
            "page_title": model_resource.page_title,
            "page_pre_title": model_resource.page_pre_title,
        }
        return templates.TemplateResponse(
            "create.html",
            context=context,
        )
    except Exception as e:
        # Handle other generic exceptions
        error_message = f"An error occurred {e}"
        context = {
            "request": request,
            "error_message": error_message,
            "resource_label": model_resource.label,
            "resource": resource,
            "inputs": inputs,
            "model_resource": model_resource,
            "page_title": model_resource.page_title,
            "page_pre_title": model_resource.page_pre_title,
        }
        return templates.TemplateResponse(
            "create.html",
            context=context,
        )
    try:
        return templates.TemplateResponse(
            f"{resource}/create.html",
            context=context,
        )
    except TemplateNotFound:
        return templates.TemplateResponse(
            "create.html",
            context=context,
        )

from ..depends import get_current_admin
@router.delete(
    "/{resource}/delete/{pk}",
    dependencies=[Depends(admin_log_delete), Depends(delete_checker)],
)
async def delete_view(request: Request, pk: str,resource:str, model: Model = Depends(get_model)):
    if model.__name__ == "Admin" and request.state.admin.id==int(pk):
        return RedirectResponse(
            url=request.headers.get("referer"), status_code=HTTP_303_SEE_OTHER
        )
    if resource=='agency':
        obj=await model.get(pk=pk).prefetch_related('qr')
        qr=await QR.get(id=obj.qr_id)

        qr.assigned=False
        qr.active=False
        await qr.save()



    
    obj = await model.get(pk=pk)
    await obj.delete()
    return RedirectResponse(
        url=request.headers.get("referer"), status_code=HTTP_303_SEE_OTHER
    )


@router.delete(
    "/{resource}/delete",
    dependencies=[Depends(admin_log_delete), Depends(delete_checker)],
)
async def bulk_delete(request: Request, ids: str, model: Model = Depends(get_model)):
    await model.filter(pk__in=ids.split(",")).delete()
    return RedirectResponse(
        url=request.headers.get("referer"), status_code=HTTP_303_SEE_OTHER
    )


@router.get('/{resource}/hide_for_all_user/{pk}')
async def hide_for_all_user(request:Request,pk:str,model:Model=Depends(get_model)):
    obj=await model.get(pk=pk)
    obj.status='all'
    await obj.save()
    return RedirectResponse(
        url=request.headers.get("referer"), status_code=HTTP_303_SEE_OTHER
    )


@router.get('/{resource}/hide_for_reported_user/{pk}')
async def hide_for_reported_user(request:Request,pk:str,model:Model=Depends(get_model)):
    obj=await model.get(pk=pk)
    obj.status='reported_user'
    await obj.save()
    return RedirectResponse(
        url=request.headers.get("referer"), status_code=HTTP_303_SEE_OTHER
    )

@router.get('/{resource}/toggle_delete/{pk}')
async def toogle_delete(request:Request,pk:str,model:Model=Depends(get_model)):
    obj=await model.get(pk=pk)
    if obj.status=='active':
        obj.status='inactive'
        await obj.save()
    else:
        obj.status='active'
        await obj.save()
    return RedirectResponse(url=request.headers.get('referer'),status_code=HTTP_303_SEE_OTHER)

@router.get('/{resource}/toggle_admin/{pk}')
async def toogle_delete(request:Request,pk:str,model:Model=Depends(get_model)):
    obj=await model.get(pk=pk)
    if obj.is_active==True:
        obj.is_active=False
        await obj.save()
    else:
        obj.is_active=True
        await obj.save()
    return RedirectResponse(url=request.headers.get('referer'),status_code=HTTP_303_SEE_OTHER)