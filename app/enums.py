from enum import Enum, IntEnum

    
class ProductType(IntEnum):
    article = 1
    page = 2

class Activity(str, Enum):
    Active = "Active"
    Inactive = "Inactive"

    def __str__(self):
        return self.value
    
class Status(IntEnum):
    on = 1
    off = 0

class Action(str, Enum):
    create = "create"
    delete = "delete"
    edit = "edit"

class Service_provider_type_enum(str, Enum):
    Civic = "Civic Services"
    Other = "Other Services"


class StrEnum(str, Enum):
    def __str__(self):
        return self.value 
    
class Method(StrEnum):
    GET = "GET"
    POST = "POST"
    DELETE = "DELETE"
    PUT = "PUT"
    PATCH = "PATCH"


class UserType(StrEnum):
    ADMIN="Admin"
    MODERATOR="Moderator"
    def __str__(self):
        return self.value


class Status(StrEnum):
    ACTIVE = "Active"
    INACTIVE = "Inactive"

    def __str__(self):
        return self.value
