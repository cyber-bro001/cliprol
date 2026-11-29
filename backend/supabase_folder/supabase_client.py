import os
from supabase import Client, create_client
from supabase_auth.errors import AuthInvalidCredentialsError
from dotenv import load_dotenv

load_dotenv()


def _required_env(name: str) -> str:
    """Read a required setting and fail during startup when it is absent."""
    value = os.getenv(name)
    if value is None or not value.strip():
        raise RuntimeError(f"Missing required backend environment variable: {name}")
    return value.strip()


SUPABASE_URL = _required_env("SUPABASE_URL")
SUPABASE_SERVICE_ROLE_KEY = _required_env("SUPABASE_SERVICE_ROLE_KEY")
SUPABASE_PUBLISHABLE_KEY = _required_env("SUPABASE_PUBLISHABLE_KEY")

if SUPABASE_SERVICE_ROLE_KEY == SUPABASE_PUBLISHABLE_KEY:
    raise RuntimeError(
        "SUPABASE_SERVICE_ROLE_KEY and SUPABASE_PUBLISHABLE_KEY must be different keys."
    )

if SUPABASE_SERVICE_ROLE_KEY.startswith("sb_publishable_"):
    raise RuntimeError(
        "SUPABASE_SERVICE_ROLE_KEY must contain a Supabase secret/service-role key, "
        "not a publishable key."
    )

if SUPABASE_PUBLISHABLE_KEY.startswith("sb_secret_"):
    raise RuntimeError(
        "SUPABASE_PUBLISHABLE_KEY must contain a publishable/anon key, not a secret key."
    )


# This privileged client is reserved for backend-only Storage operations and
# token verification. User-owned database operations must use create_user_client.
supabase: Client = create_client(
    SUPABASE_URL,
    SUPABASE_SERVICE_ROLE_KEY
)


def create_user_client(access_token: str) -> Client:
    """Create a request-local client whose database and Storage calls use this user JWT."""
    client = create_client(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY)
    # PostgREST and Storage share this request-local headers mapping. Do not
    # mutate the module-level client: requests can run concurrently.
    client.options.headers["Authorization"] = f"Bearer {access_token}"
    return client


def get_user_from_token(access_token: str):
    response = supabase.auth.get_user(access_token)

    if not response.user:
        raise AuthInvalidCredentialsError("Invalid authentication token")

    return response.user
