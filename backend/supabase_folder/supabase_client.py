from supabase import Client, create_client
from supabase_auth.errors import AuthInvalidCredentialsError

from settings import settings


# This privileged client is reserved for backend-only operations and token
# verification. User-owned database operations must use create_user_client.
supabase: Client = create_client(
    settings.supabase_url,
    settings.supabase_service_role_key,
)


def create_user_client(access_token: str) -> Client:
    """Create a request-local client whose database and Storage calls use this user JWT."""
    client = create_client(settings.supabase_url, settings.supabase_publishable_key)
    # PostgREST and Storage share this request-local headers mapping. Do not
    # mutate the module-level client: requests can run concurrently.
    client.options.headers["Authorization"] = f"Bearer {access_token}"
    return client


def get_user_from_token(access_token: str):
    response = supabase.auth.get_user(access_token)

    if not response.user:
        raise AuthInvalidCredentialsError("Invalid authentication token")

    return response.user
