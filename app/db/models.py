
from tortoise import Model, fields
from tortoise.contrib.pydantic import pydantic_model_creator
from app.db import models
from tortoise.contrib.postgres.fields import ArrayField
from app.utils.fastapi_admin.models import AbstractAdmin
from tortoise.contrib.postgres.indexes import GinIndex
#from app import enum
from enum import Enum
import datetime
class Permission(str, Enum):
    create = "create"
    delete = "delete"
    update = "update"
    read = "read"


from app.utils.fastapi_admin.models import (
    AbstractPermission,
    AbstractResource,
    AbstractRole,
    AbstractLog
)
class Log(AbstractLog):
    class Meta:
        ordering = ["-id"]


class Resource(AbstractResource):
    pass


class Permission(AbstractPermission):
    pass


class Role(AbstractRole):
    pass




class UserEnum(Enum):
    CITIZEN = "citizen"
    AGENCY = "agency"

class Priority(Enum):
    NONE="None"
    LOW="Low"
    HIGH="High"
    NORMAL="Normal"

class Status(Enum):
    NONE="None"
    new="New"
    VIEWED="Viewed"
    REPLIED="Replied"
    CLOSED="Closed"


class AgencyStatusEnum(Enum):
    ACTIVE = "active"
    DELETED = "deleted"
    def __str__(self):
        return f"{self.value}"

class Category(Enum):
    NONE="none"
    RESTAURANT = "restaurant"
    GROCERY= "grocery"
    CLOTHING="clothing"
    ELECTRONICS="electronics"
    BOOKSTORE="bookstore"
    PROFESSIONAL_SERVICES="professional_services"

    def __str__(self):
        return f"{self.value}"



# This is an abstract model. No table will be created for this model.
class Admin(AbstractAdmin):
    last_login = fields.DatetimeField(description="Last Login", default=datetime.datetime.now)
    # token=fields.CharField(max_length=256, null=True)
    # email = fields.CharField(max_length=200, default="")
    created_at = fields.DatetimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.pk}#{self.username}"
    

class User(Model):
    phone = fields.CharField(max_length=10000, null=False, )
    
    usr_type = fields.CharEnumField(max_length=10000, enum_type=UserEnum, null=False, default=UserEnum.CITIZEN, )
    email = fields.CharField(max_length=10000, null=True, default="launchx@launchxlabs.com",)
    referral_post_id=fields.IntField(null=True)
    password = fields.CharField(max_length=10000, null=False, default="launchx1",)
    created_at = fields.DatetimeField(auto_now=True, )
    profile_completed=fields.BooleanField(default=False)


    class Meta:
        table = "user"
    def __str__(self):
        return f"{self.phone}"



class OTP(Model):
    phone = fields.CharField(max_length=10000, null=False, )
    otp = fields.IntField(max_length=10000, null=False, )
    num_attempts = fields.IntField(max_length=10000, null=False, )
    status = fields.CharField(max_length=10000, null=False, )
    valid_till = fields.DatetimeField()
    created_at = fields.DatetimeField(auto_now=True, )
    class Meta:
        table = "otp"

class EmailVerify(Model):
    
    otp = fields.IntField(max_length=10000, null=False, )
    num_attempts = fields.IntField(max_length=10000, null=False, )
    email=fields.CharField(max_length=10000,)
    status = fields.CharField(max_length=10000, null=False, )
    valid_till = fields.DatetimeField()
    created_at = fields.DatetimeField(auto_now=True, )
    class Meta:
        table="emailverify"

class Agency(Model):
    handle = fields.CharField(max_length=10000,unique=True )
    ok=ArrayField(element_type="text",null=True)
    nok=ArrayField(element_type="text",null=True)
    name = fields.CharField(max_length=10000, null=False, )
    logo_url = fields.CharField(max_length=10000, null=True,default="https://acmeconstructions.com/wp-content/uploads/elementor/thumbs/Asset-5-om4ok05j4tt9orya0yevf9umb1hw278tki9gn160h4.png" )
    logo_thumbnail_url = fields.CharField(max_length=10000, null=False, )
    hashtag_description1=fields.JSONField(null=True)
    latitude=fields.FloatField(default=0.0)
    longitude=fields.FloatField(default=0.0)
    address = fields.CharField(max_length=10000, null=True, )
    admin = fields.ForeignKeyField('us.User', null=False, )
    phones=fields.CharField(max_length=10000,null=True) # Comma separated phones
    emails=fields.CharField(max_length=10000,null=True) # Comma separated emails 
    status=fields.CharEnumField(enum_type=AgencyStatusEnum,default=AgencyStatusEnum.ACTIVE,max_length=10000)
    city=fields.ForeignKeyField('us.City',related_name="agencies",default=None)
    hashtags=ArrayField(element_type="text",null=True)
    created_at = fields.DatetimeField(auto_now_add=True, )
    num_followers=fields.IntField(null=True,default=0)
    locality_name=fields.TextField(default="Bellandur",null=True)
    category=fields.CharEnumField(enum_type=Category,default=Category.NONE,max_length=10000)
    location=fields.TextField(null=True)
    
    qr= fields.ForeignKeyField(
        "us.QR",null=True, related_name="agencies",on_delete=fields.CASCADE
    )


    def __str__(self):
        return f"{self.name}"
    
    
    class Meta:
        ordering = ["-created_at"]
        table = "agency"
        indexes = [GinIndex(fields=["hashtags"])]


class Service_provider(Model):
    service_provider_name=fields.TextField(null=True)
    user=fields.TextField(null=True)
    date=fields.DatetimeField()
    hashtags=ArrayField(null=True)
    ok=ArrayField(element_type="text",null=True)
    nok=ArrayField(element_type="text",null=True)
    post_summary=fields.TextField(null=True)
    priority=fields.CharEnumField(enum_type=Priority,default=Priority.NONE,max_length=10000)
    status=fields.CharEnumField(enum_type=Status,default=Status.NONE,max_length=10000)
    post=fields.ForeignKeyField('us.Post',related_name='service_provider',null=True)
    agency=fields.ForeignKeyField('us.Agency',related_name='service_provider',null=True)
    reason=fields.TextField(null=True)
    reopened_time=fields.DatetimeField(null=True, )
    viewed_time=fields.DatetimeField(null=True, )
    replied_time=fields.DatetimeField(null=True, )
    closed_time=fields.DatetimeField(null=True, )
    reopen_viewed_time=fields.DatetimeField(null=True, )
    reopen_replied_time=fields.DatetimeField(null=True, )
    reopen_closed_time=fields.DatetimeField(null=True, )



        



        

class HashtagLocality(Model):
    locality = fields.ForeignKeyField('us.Locality',related_name='hashtag_locality')
    hashtag = fields.CharField(max_length=10000)
    count = fields.IntField(default=0)
    created_at = fields.DatetimeField(auto_now_add=True, )
    num_followers=fields.IntField(default=0,null=True)
    type=fields.TextField(null=True)
    class Meta:
        ordering = ["-created_at"]
        table = "hashtag_locality"


class Citizen(Model):
    username = fields.CharField(max_length=10000,null=False, )
    locality=fields.ForeignKeyField('us.Locality',related_name='user',null=True,default=1)
    user = fields.ForeignKeyField('us.User', null=False, )
    name = fields.CharField(max_length=10000, null=True, )
    email=fields.CharField(max_length=10000,null=True)
    image_url=fields.CharField(max_length=10000,null=True,)
    latitude = fields.FloatField(null=False, default=0.0, )
    longitude = fields.FloatField(null=False, default=0.0, )
    #user_profile = fields.BooleanField(default=False,)
    email_verify=fields.BooleanField(null=False,default=False)
    created_at = fields.DatetimeField(auto_now=True, )

   
    class Meta:
        ordering = ["-created_at"]
        table = "citizen"

class City(Model):
    name=fields.CharField(max_length=10000,unique=True)
    state=fields.CharField(max_length=10000,)
    country=fields.CharField(max_length=10000,)
    latitude = fields.FloatField(null=False, default=0.0, )
    longitude = fields.FloatField(null=False, default=0.0, )
    class Meta:
        table="city"
    def __str__(self) -> str:
        return f"{self.name}, {self.state}, {self.country}"


class Share(Model):
    post=fields.ForeignKeyField('us.Post', null=False, related_name="share")
    citizen=fields.ForeignKeyField('us.Citizen',null=False,related_name="share")
    created_at=fields.DatetimeField(auto_now_add=True)


class Post(Model):
    text = fields.CharField(max_length=10000, null=False,db_index=True )
    text_html=fields.CharField(max_length=10000, null=True,db_index=True )
    text_json=fields.CharField(max_length=10000, null=True,db_index=True )
    citizen = fields.ForeignKeyField('us.Citizen', null=False,related_name='post')
    post_type = fields.CharField(max_length=10000, null=False, default="citizen", ) # individual/community
    ip_address = fields.CharField(max_length=10000, null=True, )
    mentions= ArrayField(element_type="text",null=True)
    hashtags =ArrayField(element_type="text",null=True)
    num_supports=fields.IntField(null=False,default=0,)
    report_image=fields.JSONField()
    locality=fields.ForeignKeyField('us.Locality',null=False,related_name='post')
    num_shares=fields.IntField(null=True,default=0)
    num_views=fields.IntField(null=True,default=0)
    latitude = fields.FloatField(null=False, default=0.0, )
    longitude = fields.FloatField(null=False, default=0.0, )
    post_origin=fields.CharField(max_length=10000,default="normal")
    # pincode=fields.IntField(null=True,)
    resolved=fields.BooleanField(default=False)
    ok=ArrayField(element_type="text",null=True)
    nok=ArrayField(element_type="text",null=True)
    loc_json=fields.JSONField(null=True)
    created_at = fields.DatetimeField(auto_now_add=True, )
    

    class Meta():
        table="post"
        
        indexes = [GinIndex(fields=["mentions","hashtags"]),
                   GinIndex(fields=["hashtags"])]
        
    def __str__(self):
        return f"{self.id}"
    


class Media(Model):
    post = fields.ForeignKeyField('us.Post', null=False, related_name="media" )
    media_type = fields.CharField(max_length=10000, null=False, default="image", ) # image/video
    url = fields.CharField(max_length=10000)
    #thumbnail_url = fields.CharField(max_length=256)
    created_at = fields.DatetimeField(auto_now_add=True, )

class Comment(Model):
    post = fields.ForeignKeyField('us.Post', null=False,related_name="comment" )
    text = fields.CharField(max_length=10000, null=False, )
    user = fields.ForeignKeyField('us.User', related_name="comment", null=True, )
    agency=fields.ForeignKeyField('us.Agency',related_name='comment',null=True)
    image_urls=fields.JSONField(null=True,blank=True,)
    citizen = fields.ForeignKeyField('us.Citizen', null=True, )
    ip_address = fields.CharField(max_length=10000, null=True, )
    created_at = fields.DatetimeField(auto_now_add=True, )
    num_likes=fields.IntField(default=0 )


class Comment_service(Model):
    post = fields.ForeignKeyField('us.Post', null=False,related_name="comment_service" )
    text = fields.CharField(max_length=10000, null=False, )
    citizen = fields.ForeignKeyField('us.Citizen', related_name="comment_service", null=True )
    image_urls=fields.JSONField(null=True,blank=True,)
    agency=fields.ForeignKeyField('us.Agency',related_name="comment_service",null=True)

    ip_address = fields.CharField(max_length=10000, null=True, )
    created_at = fields.DatetimeField(auto_now_add=True, )
    num_likes=fields.IntField(default=0 )
class Report_status_enum(Enum):
    HIDDENFROMALLUSER="Hidden from all user"
    HIDDENFROMREPORTED_USER="Hidden from reported user"
    
class Report(Model):

    post = fields.ForeignKeyField("us.Post",null=True,related_name="reported_post")
    posted_by = fields.ForeignKeyField("us.Citizen",null=True,related_name="posted_by")
    reported_by=fields.ForeignKeyField("us.Citizen",related_name="reported_by",null=False)
    
    reported_on = fields.DatetimeField(auto_now=True)
    reason = fields.CharField(max_length=10000, null=False)
    status=fields.CharEnumField(Report_status_enum,null=False,default=Report_status_enum.HIDDENFROMREPORTED_USER,max_length=500)

#     status = fields.CharEnumField(enums.Hidden, default=enums.Hidden.Hidden_From_Reported_User)

# class Hidden(str, Enum):
#     Hidden_From_Reported_User = "Hidden From Reported User"
#     Hidden_From_All_Users = "Hidden From All Users"

#     def __str__(self):
#         return self.value
class CommentLike(Model):
    citizen=fields.ForeignKeyField('us.Citizen',null=False,related_name='citizen')
    comment=fields.ForeignKeyField('us.Comment',null=False,related_name='comments')
    created_at=fields.DatetimeField(auto_now_add=True)
    active=fields.BooleanField(default=True,)
    class Meta:
        
        table = "comment_like"


class Support(Model):
    user = fields.ForeignKeyField('us.User', null=False, )
    citizen=fields.ForeignKeyField('us.Citizen',null=True)
    post = fields.ForeignKeyField('us.Post', null=False,related_name="support" )
    created_at = fields.DatetimeField(auto_now=True, )
    active=fields.BooleanField(default=True,)
    color=fields.TextField(default="black",null=True,)

    class Meta:
        
        table = "support"
    

class Locality(Model):
    city=fields.ForeignKeyField('us.City',related_name="locality" )
    
    pincode=fields.IntField(null=True)
    name=fields.CharField(max_length=10000,null=True)
   
    class Meta:
        table="locality"

class Agency_follow(Model):
    citizen=fields.ForeignKeyField('us.Citizen',related_name="agency_follow")
    agency=fields.ForeignKeyField('us.Agency',related_name="agency_follow")
    status=fields.BooleanField(default=False,)
    class Meta:
        table="agency_follow"
class Agency_credential(Model):
    agency=fields.ForeignKeyField('us.Agency',related_name="Agency_credential",null=True)
    username=fields.TextField(null=True)
    password=fields.TextField(null=True)

class Agency_OTP(Model):
    otp = fields.IntField(max_length=10000, null=False, )
    num_attempts = fields.IntField(max_length=10000, null=False, )
    email=fields.CharField(max_length=10000,)
    status = fields.CharField(max_length=10000, null=False, )
    valid_till = fields.DatetimeField()
    created_at = fields.DatetimeField(auto_now_add=True, )


 
class Hashtag_locality_follow(Model):
    citizen=fields.ForeignKeyField('us.Citizen',related_name="hashtag_locality_follow")
    hashtag_locality=fields.ForeignKeyField('us.HashtagLocality',related_name="hashtag_locality_follow")
    status=fields.BooleanField(default=False,)

    class Meta:
        table="hashtag_locality_follow"

class QR(Model):

    qr_code=fields.IntField(NULL=True,unique=True)
    qr_url=fields.TextField(null=True)
    qr_image=fields.TextField(null=True)
    assigned=fields.BooleanField(null=True,default=False)
    created_at = fields.DatetimeField(auto_now_add=True)
    active=fields.BooleanField(null=True,default=False)
    

    class Meta:
        ordering = ["-created_at"]
        table = "qr"
    def __str__(self):
        return f"{self.qr_code}"
class admin_token(Model):
    admin=fields.ForeignKeyField('us.Admin')
    token=fields.CharField(max_length=10000,null=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    update_at=fields.DatetimeField(auto_now_add=True)
    class Meta:
        table = "admin_token"

