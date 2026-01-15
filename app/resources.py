from app.utils.fastapi_admin.widgets.displays import Display
# import os
from typing import Optional, List
from starlette.requests import Request
from tortoise import Model as TortoiseModel
from tortoise.contrib.postgres.fields import ArrayField
from app import enums
from app.config import BASE_DIR
from app.utils.fastapi_admin.resources import Dropdown
from app.db.models import Agency, City,  Admin,QR

# from fastapi_admin.providers.import_export import ImportExportProvider
from app.utils.fastapi_admin.app import app
from tortoise.models import QuerySet
from app.utils.fastapi_admin.enums import Method
# , Action, Dropdown, Link, ToolbarAction
from app.utils.fastapi_admin.resources import ToolbarAction
from app.utils.fastapi_admin.file_upload import FileUpload
from app.utils.fastapi_admin.resources import Field, Model
from app.utils.fastapi_admin.widgets import displays, filters, inputs
# from fastapi_admin.widgets import Dropdown
# from app.enums import Activity
from app.utils.fastapi_admin.resources import Action, Link
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
# from app.db.models import StatusEnum
# from fastapi_admin.widgets import Select
# from enum import Enum
# from app.resources import CategoryResource
# from app.resources import ProductResource


@app.register
class Dashboard(Link):
    label = "Dashboard"
    icon = "fas fa-home"
    url = "/admin"


# @app.register
# class AdminResource(Model):

#     label = "Admin"

#     model = Admin
#     icon = "fas fa-users"
#     page_title = "Admin List"

#     filters = [
#         filters.Search(
#             name="username",
#             label="Username",
#             search_mode="icontains",
#             placeholder="Search for username",
#         ),
#         # filters.Date(name="created_at", label="Created"),
#     ]

#     fields = [
#         "username",
#         Field(
#             name="password",
#             label="Password",
#             display=displays.InputOnly(),
#             input_=inputs.Password(),
#         ),
#         # Field(name="email", label="Email", input_=inputs.Email()),
#         "created_at",
#     ]


class link(Display):

    template = "widgets/displays/link.html"

    def __init__(self):
        super().__init__()


class Display(Display):

    template = "widgets/displays/link.html"

    def __init__(self, width: Optional[str] = None):
        super().__init__()
        self.width = width

    def context(self, request: Request, field: Field, obj: dict) -> dict:
        return {
            "value": obj.get(field.name),
            "width": self.width,
        }
    
class PostDisplay(Display):

    template = "widgets/displays/detail.html"

    def __init__(self, width: Optional[str] = None):
        super().__init__()
        self.width = width

    def context(self, request: Request, field: Field, obj: dict) -> dict:
        return {
            "value": obj.get(field.name),
            "width": self.width,
        }

from tortoise.fields import BooleanField, DateField, DatetimeField, JSONField
from tortoise.fields.data import CharEnumFieldInstance, IntEnumFieldInstance, IntField, TextField,CharField
from app.utils.fastapi_admin.exceptions import NoSuchFieldFound
from tortoise import ForeignKeyFieldInstance, ManyToManyFieldInstance
from app.db.models import User,AgencyStatusEnum
@app.register
class Agency_admin(Model):

    label = "Service Provider"

    model = Agency
    icon = "fas fa-bars"
    # page_pre_title = "Service Providers List"
    page_title = "Service Providers List"
    columns = {"id": {"visible": False}}

    filters = [
        filters.Search(
            name="name",
            label="Name",
            search_mode="icontains",
            placeholder="Search for name",
        ),
        filters.Search(
            name="handle",
            label="Handle",
            search_mode="icontains",
            placeholder="Search for handle",
        ),
        filters.ForeignKey(
            model=City,
            name="city_id",
            label="City",
            # search_mode="icontains",
            # placeholder="Search for location",
        ),
        filters.Search(
            name="phones",
            label="Phone",
            search_mode="icontains",
            placeholder="Search for phone",
        ),
        filters.Enum(AgencyStatusEnum, name="status", label="Status",enum_type=str),
        
    ]

    fields = [
        "name",
         "handle",
          "category",

        # Field(
        #     name="hashtags",
        #     label="Hashtags",
        #     input_=inputs.Input(help_text="Ex. #tag1,#tag2"),),
            Field(
            name="ok",
            label="OK_Hashtags",
            input_=inputs.Input(help_text="Ex. #tag1,#tag2"),),
            Field(
            name="nok",
            label="NOK_Hashtags",
            input_=inputs.Input(help_text="Ex. #tag1,#tag2"),),
              Field(
            name="qr_id",
            label="qr_code",
            input_=inputs.ForeignKey(model=QR,accesing_model=Agency),
        
        ), Field(
            name="city_id",
            label="city",
            input_=inputs.ForeignKey(model=City,accesing_model=Agency),
        
        ),

"location"
,       
       
     "locality_name",
     "latitude",
     "longitude",
      "phones",
        "emails",
      
        Field(
            name="logo_url",
            label="Logo",
            display=displays.Image(width="40"),
        ),
        Field(
            name="logo_thumbnail_url",
            label="Thumbnail",
            display=displays.Image(width="25"),
        ),
       
       
        "status",
       

      
    ]

@app.register

class QR(Model):

    label = "QR CODE"

    model = QR
    icon = "fas fa-bars"
    # page_pre_title = "Service Providers List"
    page_title = "QR Code List"
    

    filters = [
        filters.Search(
            name="qr_code",
            label="QR CODE",
            search_mode="icontains",
            placeholder="Search for qr code",
        ),
        filters.Search(
            name="qr_url",
            label="QR URL",
            search_mode="icontains",
            placeholder="Search for qr url",
        ),
       
      
         
        
        
    ]

    fields = [
        "qr_code",
       Field(
                name="qr_url",
                label="QR URL",
                display=displays.Link(),
                input_=inputs.Input()
                
            ),
        Field(
                name="qr_image",
                label="QR image",
                display=displays.Link(),
                input_=inputs.Input()
                
            ),

       
        "assigned",
        "active"

      
    ]

   

@app.register
class City(Model):

    label = "City"

    model = City
    icon = "fas fa-map-marker"
    page_title = "Cities List"

    filters = [
        filters.Search(
            name="name",
            label="City",
            search_mode="icontains",
            placeholder="Search for city",
        ),
        filters.Search(
            name="state",
            label="State",
            search_mode="icontains",
            placeholder="Search for state",
        ),
    ]

    fields = [
        # "id",
        "name",
        "state",
        "country",
        "latitude",
        "longitude"
    ]

    columns = {"id": {"visible": False}}






@app.register

class AdminResource(Model):
    label = "Admin"
    model = Admin
    icon = "fas fa-user"
    page_pre_title = "admin list"
    page_title = "Admin Model"
    filters = [
        filters.Search(
            name="username",
            label="Name",
            search_mode="contains",
            placeholder="Search for username",
        ),
        filters.Date(name="created_at", label="CreatedAt", placeholder="Filter by created_at"),
        filters.Enum(
            enum=enums.UserType,
            name="user_type",
            label="User Type",
            enum_type=str,
            
        ),
        filters.Enum(
            enum=enums.Activity,
            name="status",
            label="Status",
            enum_type=str,
        ),
    ]
    fields = [
        "id",
        "username",
        Field(
            name="password",
            label="Password",
            display=displays.InputOnly(),
            input_=inputs.Password(help_text="Password will auto hash when changed"),
        ),
       "user_type",
       "status",
        
       
        
      
        "created_at",
    ]
    async def get_bulk_actions(self, request: Request) -> List[Action]:
        return []

from app.utils.fastapi_admin.i18n import _
from app.db.models import Report_status_enum,Report
@app.register
class Report_admin(Model):

    label = "Reports"

    model = Report
    icon = "fas fa-exclamation-circle"
    page_title = "Reported Posts"
    page_size = 50
    filters = [
        filters.Search(
            name="reason",
            label="Reason",
            search_mode="icontains",
            placeholder="Search for reason",
        ), 
         filters.Enum(
            enum=Report_status_enum,
            enum_type=str,
            name="status",
            label="status",
            
        ), ]
    

    fields = [
    Field(
                name="post_id",
                label="Post",
                display=PostDisplay(),
                input_=inputs.DisplayOnly()
                
            ),
    "reported_on",
    Field(
                name="reported_by_id",
                label="Reported By",
                display=displays.Display(),
                input_=inputs.DisplayOnly()
            ),
            Field(
                name="posted_by_id",
                label="Posted By",
                display=displays.Display(),
                input_=inputs.DisplayOnly()
            ),
    
    
    Field(
                name="reason",
                label="Reason",
                display=displays.Display(),
                input_=inputs.DisplayOnly()
            ),
    
    "status"
       
    ]
    
    async def get_toolbar_actions(self, request: Request) -> List[ToolbarAction]:
        return []
    async def get_actions(self, request: Request) -> List[Action]:
        return [
            Action(
                label=_("update"),
                icon="fas fa-edit",
                name="update",
                method=enums.Method.GET,
                ajax=False,
            ),
        ]
    async def get_bulk_actions(self, request: Request) -> List[Action]:
        return []