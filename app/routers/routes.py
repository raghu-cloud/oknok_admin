from fastapi import Depends,Path  # , HTTPException
from starlette.requests import Request
from app.utils.fastapi_admin.app import app
from app.utils.fastapi_admin.depends import get_resources
from app.utils.fastapi_admin.template import templates
from app.db.models import Agency
# from starlette.responses import RedirectResponse
# from starlette.status import HTTP_303_SEE_OTHER, HTTP_404_NOT_FOUND
from app.utils.fastapi_admin.depends import get_model, get_model_resource, get_resources
from app.utils.fastapi_admin.resources import Model as ModelResource
from app.utils.fastapi_admin.resources import render_values
from jinja2.exceptions import TemplateNotFound
from tortoise import Model


@app.get("/")
async def home(
    request: Request,
    resources=Depends(get_resources)
):
    return templates.TemplateResponse(
        "dashboard.html",
        context={
            "request": request,
            "resources": resources,
            "resource_label": "Dashboard",
            "page_pre_title": "Overview",
            "page_title": "Dashboard",
        },
    )



@app.get("/agency/list")
async def list_view(
    request: Request,
    model: Model = Depends(get_model),
    resources=Depends(get_resources),
    model_resource: ModelResource = Depends(get_model_resource),
    resource: str = 'agency',
    page_size: int = 10,
    page_num: int = 1,
):
    fields_label = model_resource.get_fields_label()
    fields = model_resource.get_fields()
    qs = model.all().prefetch_related('city')
    params, qs = await model_resource.resolve_query_params(request, dict(request.query_params), qs)
    filters = await model_resource.get_filters(request, params)
    total = await qs.count()
    if page_size:
        qs = qs.limit(page_size)
    else:
        page_size = model_resource.page_size
    qs = qs.offset((page_num - 1) * page_size)
    objects = await qs
    values = [
    {
        "id": obj.id,
        "name": obj.name,
        "handle": obj.handle,
        "hashtag": obj.hashtag,
        "phone": obj.phone,
        "email": obj.email,
        "logo_url": obj.logo_url,
        "logo_thumbnail_url": obj.logo_thumbnail_url,
        "website_url": obj.website_url,
        "city": obj.city.name if obj.city else None,
        "status": obj.status,
    }
    for obj in objects
]

    print("++++++++++===========Values===========+++++++")
    print(values)
    print("++++++++++======================+++++++")
    rendered_values, row_attributes, column_attributes, cell_attributes = await render_values(
        request, model_resource, fields, values
    )
    context = {
        "request": request,
        "resources": resources,
        "fields_label": fields_label,
        "fields": fields,
        "values": values,
        "row_attributes": row_attributes,
        "column_attributes": column_attributes,
        "cell_attributes": cell_attributes,
        "rendered_values": rendered_values,
        "filters": filters,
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
    print("++++++++++=======hello===============+++++++")
    print(context.get("fields"))
    print("++++++++++======================+++++++")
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
