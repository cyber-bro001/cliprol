# Backend setup

## System requirements

Install these prerequisites and make them available on your `PATH`:

- Python
- FFmpeg
- Deno (verified working with version 2.9.7)

Deno is required by yt-dlp for YouTube JavaScript challenge support. It is a
system dependency and must be installed separately, not through `requirements.txt`.

## Python dependencies

With your Python virtual environment activated, run from the repository root:

```sh
python -m pip install -r backend/requirements.txt
```

The requirements pin `yt-dlp[default]==2026.8.19`, including yt-dlp's default
dependencies. The verified working setup used yt-dlp-ejs 0.8.0.

## Backend environment

The backend requires these variables in its environment (normally in
`backend/.env` for local development):

- `SUPABASE_URL` — the Supabase project URL.
- `SUPABASE_SERVICE_ROLE_KEY` — the server-only service-role/secret key. Never
  expose this value to the browser or commit it to Git.
- `SUPABASE_PUBLISHABLE_KEY` — the public publishable/anon key used when
  creating request-scoped clients that carry the authenticated user's JWT.

The service-role and publishable keys must be separate credentials. The backend
fails during startup if either is missing, if both values are identical, or if
a modern publishable key is supplied as the service-role key. Do not copy the
frontend's `VITE_SUPABASE_ANON_KEY` into `SUPABASE_SERVICE_ROLE_KEY`.

Keep frontend variables in the frontend environment and backend secrets in the
backend environment. Do not paste secret key values into logs, issues, or chat.

## Verify installation

Run these commands in the same environment used to start the backend:

```sh
deno --version
ffmpeg -version
yt-dlp --version
```

The yt-dlp version should be `2026.8.19`. Direct YouTube downloads and full
Cliprol YouTube URL processing have been verified with this setup.

## Optional YouTube browser authentication

Public videos continue to download without authentication. For a video that
requires an account the local backend can optionally ask yt-dlp to read the
YouTube session from a supported browser profile on the same machine.

Set one browser name in the backend environment:

```env
YTDLP_COOKIES_FROM_BROWSER=firefox
```

Supported values are `brave`, `chrome`, `chromium`, `edge`, `firefox`,
`opera`, `safari`, `vivaldi`, and `whale`. Leave the variable unset to
disable browser-cookie access. The backend process must run as the OS user
whose browser profile contains the signed-in YouTube session. Browser cookie
access can depend on the browser, profile, and desktop keyring configuration;
close the browser if yt-dlp reports that its cookie database is locked.

This is a local-development option, not per-Cliprol-user authentication. A
deployed backend cannot read a creator's browser on their device. Do not copy
your browser cookie database or exported cookies into the repository, shared
storage, logs, or chat. Browser cookies are sensitive session credentials.
This setting does not bypass YouTube access controls and cannot grant access
to private, deleted, or otherwise unavailable videos. Use it only for content
you are authorized to access and where the platform permits the retrieval.

## Upload size limit

Uploaded videos are limited to 3 GiB by default. Set `MAX_UPLOAD_BYTES` in the
backend environment to override the limit. Requests with an oversized declared
`Content-Length` are rejected before multipart parsing; the parsed file size is
also checked before processing. Configure the hosting proxy with a matching
body-size limit so requests without `Content-Length` are bounded during upload.


## Remote video URL validation

The backend independently validates URL submissions. The current supported
hosts are `youtube.com`, `www.youtube.com`, `m.youtube.com`, and
`youtu.be`; only HTTP(S) links are accepted. Other hosts, embedded URL
credentials, nonstandard ports, and links without a video path are rejected.
This server-side check is required even though the frontend validates input.


## Remote video source registry

Remote URL validation is provider-agnostic. The backend keeps the explicitly
supported providers and their approved hostnames in
`downloader/sources.py`; the shared validator applies protocol, host,
credential, port, and path checks independently of any one provider.

YouTube is currently the only registered source. To add another provider,
register its provider key and approved hostnames, then verify that the downloader
supports its URLs and media behavior before enabling it. If its download flow
differs, implement a provider-specific downloader adapter rather than adding
provider branches to the API route. Registering a hostname alone does not
guarantee extractor support or override provider terms.


## Application configuration

Backend configuration is centralized in `settings.py`. It validates Supabase
credentials and URL, CORS origins, and upload-size limits at startup.

Set `CORS_ORIGINS` to a comma-separated list of exact frontend origins in the
backend environment, for example:

```env
CORS_ORIGINS=https://your-frontend.example,http://localhost:5173
MAX_UPLOAD_BYTES=3221225472
```

When `CORS_ORIGINS` is omitted, only `http://localhost:5173` is allowed as a
local-development default. Production deployments must explicitly configure
their frontend origin(s). Do not use wildcard origins with credentials.

`MAX_UPLOAD_BYTES` must be a positive integer. The same centralized setting is
used by the upload route and the application-level Content-Length middleware.


## Dependency management rule

Every new third-party dependency introduced by backend code or tests must be
declared in `backend/requirements.txt` with an explicit version before the
change is considered complete. This includes packages imported only by tests.
Do not add Python standard-library modules (for example `json`, `unittest`,
`dataclasses`, or `urllib`) to the requirements file.

Before adding a package, check whether the required functionality is already
provided by Python, an existing direct dependency, or an existing transitive
dependency that the project intentionally relies on. Prefer declaring a
package directly when application code imports it, even if it is currently
installed transitively.

For frontend dependencies, update `frontend/package.json` and regenerate
`frontend/package-lock.json` with npm. Do not hand-edit the lockfile.

Every implementation pass that introduces dependencies must report:
- the package and pinned version;
- why it is required and where it is used;
- whether it is a runtime or test/development dependency;
- the installation and verification commands.

Before handoff, verify dependency consistency using a clean install where
possible: `python -m pip install -r backend/requirements.txt` for the backend
and `npm ci` in `frontend/` for the frontend. Then run the relevant tests.


## Gemini long-video analysis

Gemini video analysis samples visual frames at 0.8 frames per second instead
of the API default of 1 frame per second. The uploaded source and its audio
remain unchanged; the lower sampling rate reduces visual input tokens so
long videos are less likely to exceed the model's input-token limit. Moment
timestamps still refer to the original video timeline.

This reduces visual token usage but does not guarantee that every video will
fit: audio and prompt tokens also count toward the model limit. If a future
source still exceeds the limit, handle that as a separate measured issue
rather than silently truncating the video.


## Processing concurrency

The current MVP uses a process-local per-project lock to prevent two requests
from processing or deleting the same project at the same time. Run the backend
as a single worker while this guard is in use. Multiple backend worker
processes do not share this lock; move to a database-backed claim only when
multi-worker processing is introduced.
