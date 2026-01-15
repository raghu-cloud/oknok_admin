from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS "aerich" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "version" VARCHAR(255) NOT NULL,
    "app" VARCHAR(100) NOT NULL,
    "content" JSONB NOT NULL
);
CREATE TABLE IF NOT EXISTS "admin" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "username" VARCHAR(50) NOT NULL UNIQUE,
    "password" VARCHAR(200) NOT NULL,
    "token" VARCHAR(500),
    "user_type" VARCHAR(9) NOT NULL  DEFAULT 'Admin',
    "status" VARCHAR(8) NOT NULL  DEFAULT 'Active',
    "last_login" TIMESTAMPTZ NOT NULL,
    "created_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP
);
COMMENT ON COLUMN "admin"."user_type" IS 'ADMIN: Admin\nMODERATOR: Moderator';
COMMENT ON COLUMN "admin"."status" IS 'ACTIVE: Active\nINACTIVE: Inactive';
COMMENT ON COLUMN "admin"."last_login" IS 'Last Login';
CREATE TABLE IF NOT EXISTS "city" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "name" VARCHAR(10000) NOT NULL UNIQUE,
    "state" VARCHAR(10000) NOT NULL,
    "country" VARCHAR(10000) NOT NULL,
    "latitude" DOUBLE PRECISION NOT NULL  DEFAULT 0,
    "longitude" DOUBLE PRECISION NOT NULL  DEFAULT 0
);
CREATE TABLE IF NOT EXISTS "emailverify" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "otp" INT NOT NULL,
    "num_attempts" INT NOT NULL,
    "email" VARCHAR(10000) NOT NULL,
    "status" VARCHAR(10000) NOT NULL,
    "valid_till" TIMESTAMPTZ NOT NULL,
    "created_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS "locality" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "pincode" INT,
    "name" VARCHAR(10000),
    "city_id" INT NOT NULL REFERENCES "city" ("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "hashtag_locality" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "hashtag" VARCHAR(10000) NOT NULL,
    "count" INT NOT NULL  DEFAULT 0,
    "created_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP,
    "num_followers" INT   DEFAULT 0,
    "locality_id" INT NOT NULL REFERENCES "locality" ("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "log" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "ip" VARCHAR(50) NOT NULL,
    "content" JSONB NOT NULL,
    "resource" VARCHAR(50) NOT NULL,
    "action" VARCHAR(50) NOT NULL  DEFAULT 'create',
    "created_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP,
    "admin_id" INT NOT NULL REFERENCES "admin" ("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "otp" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "phone" VARCHAR(10000) NOT NULL,
    "otp" INT NOT NULL,
    "num_attempts" INT NOT NULL,
    "status" VARCHAR(10000) NOT NULL,
    "valid_till" TIMESTAMPTZ NOT NULL,
    "created_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS "permission" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "label" VARCHAR(50) NOT NULL,
    "resource" VARCHAR(50) NOT NULL,
    "permission" VARCHAR(6) NOT NULL  DEFAULT 'read'
);
COMMENT ON COLUMN "permission"."permission" IS 'create: create\ndelete: delete\nupdate: update\nread: read';
CREATE TABLE IF NOT EXISTS "qr" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "qr_code" INT NOT NULL UNIQUE,
    "qr_url" TEXT,
    "qr_image" TEXT,
    "assigned" BOOL   DEFAULT False,
    "created_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP,
    "active" BOOL   DEFAULT False
);
CREATE TABLE IF NOT EXISTS "resource" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "label" VARCHAR(50) NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS "role" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "label" VARCHAR(50) NOT NULL
);
CREATE TABLE IF NOT EXISTS "user" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "phone" VARCHAR(10000) NOT NULL,
    "usr_type" VARCHAR(10000) NOT NULL  DEFAULT 'citizen',
    "email" VARCHAR(10000)   DEFAULT 'launchx@launchxlabs.com',
    "referral_post_id" INT,
    "password" VARCHAR(10000) NOT NULL  DEFAULT 'launchx1',
    "created_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP,
    "profile_completed" BOOL NOT NULL  DEFAULT False
);
COMMENT ON COLUMN "user"."usr_type" IS 'CITIZEN: citizen\nAGENCY: agency';
CREATE TABLE IF NOT EXISTS "agency" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "handle" VARCHAR(10000) NOT NULL UNIQUE,
    "ok" text[],
    "nok" text[],
    "name" VARCHAR(10000) NOT NULL,
    "logo_url" VARCHAR(10000)   DEFAULT 'https://acmeconstructions.com/wp-content/uploads/elementor/thumbs/Asset-5-om4ok05j4tt9orya0yevf9umb1hw278tki9gn160h4.png',
    "logo_thumbnail_url" VARCHAR(10000) NOT NULL,
    "hashtag_description1" JSONB,
    "latitude" DOUBLE PRECISION NOT NULL  DEFAULT 0,
    "longitude" DOUBLE PRECISION NOT NULL  DEFAULT 0,
    "address" VARCHAR(10000),
    "phones" VARCHAR(10000),
    "emails" VARCHAR(10000),
    "status" VARCHAR(10000) NOT NULL  DEFAULT 'active',
    "hashtags" text[],
    "created_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP,
    "num_followers" INT   DEFAULT 0,
    "locality_name" TEXT,
    "category" VARCHAR(10000) NOT NULL  DEFAULT 'none',
    "location" TEXT,
    "admin_id" INT NOT NULL REFERENCES "user" ("id") ON DELETE CASCADE,
    "city_id" INT NOT NULL REFERENCES "city" ("id") ON DELETE CASCADE,
    "qr_id" INT REFERENCES "qr" ("id") ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS "idx_agency_hashtag_2a0efa" ON "agency" USING GIN ("hashtags");
COMMENT ON COLUMN "agency"."status" IS 'ACTIVE: active\nDELETED: deleted';
COMMENT ON COLUMN "agency"."category" IS 'NONE: none\nRESTAURANT: restaurant\nGROCERY: grocery\nCLOTHING: clothing\nELECTRONICS: electronics\nBOOKSTORE: bookstore';
CREATE TABLE IF NOT EXISTS "citizen" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "username" VARCHAR(10000) NOT NULL,
    "name" VARCHAR(10000),
    "email" VARCHAR(10000),
    "image_url" VARCHAR(10000),
    "latitude" DOUBLE PRECISION NOT NULL  DEFAULT 0,
    "longitude" DOUBLE PRECISION NOT NULL  DEFAULT 0,
    "email_verify" BOOL NOT NULL  DEFAULT False,
    "created_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP,
    "locality_id" INT   DEFAULT 1 REFERENCES "locality" ("id") ON DELETE CASCADE,
    "user_id" INT NOT NULL REFERENCES "user" ("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "agency_follow" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "status" BOOL NOT NULL  DEFAULT False,
    "agency_id" INT NOT NULL REFERENCES "agency" ("id") ON DELETE CASCADE,
    "citizen_id" INT NOT NULL REFERENCES "citizen" ("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "hashtag_locality_follow" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "status" BOOL NOT NULL  DEFAULT False,
    "citizen_id" INT NOT NULL REFERENCES "citizen" ("id") ON DELETE CASCADE,
    "hashtag_locality_id" INT NOT NULL REFERENCES "hashtag_locality" ("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "post" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "text" VARCHAR(10000) NOT NULL,
    "text_html" VARCHAR(10000),
    "text_json" VARCHAR(10000),
    "post_type" VARCHAR(10000) NOT NULL  DEFAULT 'citizen',
    "ip_address" VARCHAR(10000),
    "mentions" text[],
    "hashtags" text[],
    "num_supports" INT NOT NULL  DEFAULT 0,
    "report_image" JSONB NOT NULL,
    "num_shares" INT   DEFAULT 0,
    "num_views" INT   DEFAULT 0,
    "latitude" DOUBLE PRECISION NOT NULL  DEFAULT 0,
    "longitude" DOUBLE PRECISION NOT NULL  DEFAULT 0,
    "post_origin" VARCHAR(10000) NOT NULL  DEFAULT 'normal',
    "loc_json" JSONB,
    "created_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP,
    "citizen_id" INT NOT NULL REFERENCES "citizen" ("id") ON DELETE CASCADE,
    "locality_id" INT NOT NULL REFERENCES "locality" ("id") ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS "idx_post_text_0e6e2a" ON "post" ("text");
CREATE INDEX IF NOT EXISTS "idx_post_text_ht_1ed0bd" ON "post" ("text_html");
CREATE INDEX IF NOT EXISTS "idx_post_text_js_2bd779" ON "post" ("text_json");
CREATE INDEX IF NOT EXISTS "idx_post_mention_b5de5e" ON "post" USING GIN ("mentions", "hashtags");
CREATE INDEX IF NOT EXISTS "idx_post_hashtag_07982a" ON "post" USING GIN ("hashtags");
CREATE TABLE IF NOT EXISTS "comment" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "text" VARCHAR(10000) NOT NULL,
    "image_urls" JSONB,
    "ip_address" VARCHAR(10000),
    "created_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP,
    "num_likes" INT NOT NULL  DEFAULT 0,
    "citizen_id" INT NOT NULL REFERENCES "citizen" ("id") ON DELETE CASCADE,
    "post_id" INT NOT NULL REFERENCES "post" ("id") ON DELETE CASCADE,
    "user_id" INT NOT NULL REFERENCES "user" ("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "comment_like" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "created_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP,
    "active" BOOL NOT NULL  DEFAULT True,
    "citizen_id" INT NOT NULL REFERENCES "citizen" ("id") ON DELETE CASCADE,
    "comment_id" INT NOT NULL REFERENCES "comment" ("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "media" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "media_type" VARCHAR(10000) NOT NULL  DEFAULT 'image',
    "url" VARCHAR(10000) NOT NULL,
    "created_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP,
    "post_id" INT NOT NULL REFERENCES "post" ("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "report" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "reported_on" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP,
    "reason" VARCHAR(10000) NOT NULL,
    "status" VARCHAR(500) NOT NULL  DEFAULT 'Hidden from reported user',
    "post_id" INT REFERENCES "post" ("id") ON DELETE CASCADE,
    "posted_by_id" INT REFERENCES "citizen" ("id") ON DELETE CASCADE,
    "reported_by_id" INT NOT NULL REFERENCES "citizen" ("id") ON DELETE CASCADE
);
COMMENT ON COLUMN "report"."status" IS 'HIDDENFROMALLUSER: Hidden from all user\nHIDDENFROMREPORTED_USER: Hidden from reported user';
CREATE TABLE IF NOT EXISTS "share" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "created_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP,
    "citizen_id" INT NOT NULL REFERENCES "citizen" ("id") ON DELETE CASCADE,
    "post_id" INT NOT NULL REFERENCES "post" ("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "support" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "created_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP,
    "active" BOOL NOT NULL  DEFAULT True,
    "color" TEXT,
    "citizen_id" INT REFERENCES "citizen" ("id") ON DELETE CASCADE,
    "post_id" INT NOT NULL REFERENCES "post" ("id") ON DELETE CASCADE,
    "user_id" INT NOT NULL REFERENCES "user" ("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "admin_token" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "token" VARCHAR(10000),
    "created_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP,
    "update_at" TIMESTAMPTZ NOT NULL  DEFAULT CURRENT_TIMESTAMP,
    "admin_id" INT NOT NULL REFERENCES "admin" ("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "role_admin" (
    "role_id" INT NOT NULL REFERENCES "role" ("id") ON DELETE CASCADE,
    "admin_id" INT NOT NULL REFERENCES "admin" ("id") ON DELETE CASCADE
);
CREATE UNIQUE INDEX IF NOT EXISTS "uidx_role_admin_role_id_cb7832" ON "role_admin" ("role_id", "admin_id");
CREATE TABLE IF NOT EXISTS "role_permission" (
    "role_id" INT NOT NULL REFERENCES "role" ("id") ON DELETE CASCADE,
    "permission_id" INT NOT NULL REFERENCES "permission" ("id") ON DELETE CASCADE
);
CREATE UNIQUE INDEX IF NOT EXISTS "uidx_role_permis_role_id_7454bb" ON "role_permission" ("role_id", "permission_id");"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        """
