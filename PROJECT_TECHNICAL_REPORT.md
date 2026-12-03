# Cliprol Project Guide (Beginner Friendly)

This is a simple guide for anyone starting on this project. The goal is to help a new developer understand what the app does, how it works, and where to start.

Product direction is defined in [Cliprol_Product_Vision.md](Cliprol_Product_Vision.md), revised 2026-10-06. Cliprol is a creator-facing content repurposing platform, with intelligent clipping as its current core capability. Broader formatting and distribution capabilities are direction, not implemented features.

Checkout audit (2026-10-06): the media milestone records historical test results, but its referenced tests, verification script, and migration are absent from this checkout. No landing/input test files or test script were found; Vitest, Testing Library, and jsdom are declared dependencies. Historical verification is not proof of this checkout's deployment state.

## 1. What this project is

Cliprol is a web app that takes a long video and finds the best short moments in it.

Example flow:

1. A user pastes a YouTube link or uploads a video.
2. The backend downloads or reads the video.
3. AI looks through the video and finds moments that feel interesting.
4. The app cuts those moments into short clips.
5. The clips are stored in cloud storage.
6. The frontend shows the clips to the user.

The current implementation focuses on intelligent clipping within the broader content repurposing direction.

---

## 2. What the app is trying to do

A creator may have a long video and want:

- short clips for TikTok, Reels, or YouTube Shorts
- the most interesting parts only
- less manual editing work

The app tries to do the boring part automatically:

- detect exciting moments
- cut the right ranges
- generate clips
- save results for the user

---

## 3. High-level architecture

This project has two main parts:

- Frontend: what the user sees and interacts with
- Backend: the logic that processes video, talks to AI, uploads clips, and handles auth

The project also uses:

- Supabase for login and storage
- Gemini AI for detecting interesting moments
- ffmpeg + moviepy for video editing
- yt-dlp to download videos from links

Think of it like this:

Frontend -> Backend -> AI/Video Tools -> Supabase Storage

---

## 4. Project folders and what they do

### Root folder

The root contains:

- `frontend/` — user interface
- `backend/` — server and media processing
- `.gitignore` — Git ignore rules

### Backend folders

#### `backend/main.py`
This is the startup file for the Python server. It creates the FastAPI app and connects the API routes.

#### `backend/routes/processing.py`
This file defines the API endpoints. These are the URLs the frontend uses when the user starts video processing.

Important routes:

- `POST /process-url` — processes a YouTube link
- `POST /upload-video` — meant for uploaded videos, but not fully implemented yet

#### `backend/services/processing_service.py`
This is the real engine of the app.

It does the following:

- creates a temporary folder for a job
- downloads the video
- sends it to AI for analysis
- extracts the best segments
- creates clips
- uploads clips to Supabase
- sends progress updates back to the frontend

#### `backend/detector/detector.py`
This file is responsible for AI detection.

It uses Gemini to look at the video and return moments like:

- start time
- end time
- why this moment is interesting4

#### `backend/downloader/downloader.py`
This file downloads the video from a URL.

It uses `yt_dlp` to fetch the video and then uses `ffmpeg` to turn it into a clean MP4.

#### `backend/editor/editor.py`
This file cuts a video into a smaller clip using the start and end times found by Gemini.

#### `backend/services/supabase_storage.py`
This file uploads clip files to Supabase storage.

#### `backend/services/project_service.py`
This file checks whether the user is allowed to process a project.

#### `backend/helpers/sse.py`
This file creates server-sent events (SSE), which are a way to send updates while a long task is running.

Example events:

- progress
- success
- error

#### `backend/supabase_folder/`
This holds the backend-side Supabase client for server tasks like auth validation and file uploads.

---

## 5. Frontend folders

### `frontend/src/main.tsx`
This is the entry point for the web app.

It:

- starts React
- wraps the app in a router
- sets up app-wide context
- shows the main app

### `frontend/src/App.tsx`
This file handles all routes.

Examples:

- `/` → landing page
- `/login` → login page
- `/signup` → signup page
- `/dashboard/new-project` → create a new processing job
- `/dashboard/process/:projectId` → processing screen
- `/dashboard/projects/:projectId` → results page

### `frontend/src/context/CliprolContext.tsx`
This is the app’s main state manager.

It keeps global data like:

- current session
- whether processing is running
- video URL
- uploaded file
- the clips found after processing
- error messages

This file acts like the app’s central brain.

### `frontend/src/lib/`
This folder contains helper logic.

Examples:

- API calls
- Supabase auth helpers
- URL validation logic
- project logic
- clip logic

### `frontend/src/pages/`
This folder contains the main pages.

Examples:

- LandingPage
- LoginPage
- SignupPage
- ProcessingPage
- ResultsPage
- Dashboard pages

### `frontend/src/components/`
This folder contains reusable UI blocks like:

- Header
- Footer
- InputSection
- ProcessingState
- ClipCard
- FAQ

---

## 6. How the app works from the user side

### Step 1: User opens the app
The user lands on the homepage and sees the landing screen.

### Step 2: User chooses input type
The user can choose either:

- YouTube link
- Upload video

### Step 3: User signs in
The app uses Supabase authentication.

The user may:

- create an account
- login with email and password

### Step 4: User creates a project
When they submit a video or link, the app creates a project record in the database.

The project stores things like:

- project title
- input type
- source URL
- user who owns it
- status

### Step 5: Processing starts
The frontend sends the request to the backend.

The backend validates the user and project ownership, then begins processing.

### Step 6: The backend works in stages
This is the real processing lifecycle:

1. Download video
2. Analyze video with AI
3. Find the best moments
4. Cut video into clips
5. Upload clips to storage
6. Return results

### Step 7: Frontend shows progress
The frontend receives live updates using SSE

Example progress messages:

- Preparing video
- Uploading video for analysis
- Analyzing video content...
- Generating the best moments
- Finalizing

### Step 8: Results are displayed
When the processing is done, the user sees a list of clips with:

- start and end times
- reason the moment is interesting
- a playable video preview
- a download button

---

## 7. How the backend works in plain English

The backend is the brain of the project.

It follows a simple pipeline:

### 1) User request arrives
A frontend request goes to `/process-url`.

### 2) Token is checked
The app checks if the user is logged in and if they own the project.

If not, the request fails.

### 3) A new job folder is created
The app makes a temporary folder to hold downloaded and processed files.

### 4) Video is downloaded
The downloader uses `yt_dlp` to get the source video.

### 5) AI analyzes the video
Gemini looks at the video and decides where the best parts are.

### 6) Clip extraction happens
For each good moment, the app cuts out a smaller video portion.

### 7) Files are uploaded
Each clip gets uploaded into Supabase storage.

### 8) The result is sent back
The backend sends the final clip data to the frontend.

---

## 8. Why SSE is important

SSE stands for Server-Sent Events.

It is used so the frontend can show live progress while the backend is still running.

Without SSE, the user would have to wait with no feedback.

The backend sends events like:

- progress
- success
- error

The frontend listens for these events and updates the UI accordingly.

---

## 9. Supabase role in the project

Supabase is used in two places:

### Frontend Supabase
Used for:

- user signup/login
- authenticated session tracking
- reading project and clip data

### Backend Supabase
Used for:

- validating user tokens
- checking project ownership
- uploading video clips to storage

This means the app has both client-side and server-side Supabase integrations.

---

## 10. Database idea (projects and clips)

The app expects at least two tables:

### `projects`
Stores each job or video processing item.

Typical fields:

- id
- user_id
- title
- input_type
- input_url
- status
- created_at

### `clips`
Stores each generated clip.

Typical fields:

- id
- project_id
- clip_url
- start_time
- end_time
- reason
- created_at

This is how the app remembers what clips were generated for each project.

---

## 11. Important files to know first

If you are a new developer, these files are the best starting point:

### Frontend

- `frontend/src/App.tsx` — app routes
- `frontend/src/context/CliprolContext.tsx` — global state
- `frontend/src/pages/ProcessingPage.tsx` — main processing flow in the browser
- `frontend/src/pages/ResultsPage.tsx` — displays final clips
- `frontend/src/lib/supabase/project.ts` — project database operations
- `frontend/src/lib/supabase/clips.ts` — clip database operations

### Backend

- `backend/main.py` — app entry point
- `backend/routes/processing.py` — API routes
- `backend/services/processing_service.py` — main workflow
- `backend/detector/detector.py` — AI moment detection
- `backend/downloader/downloader.py` — download logic
- `backend/editor/editor.py` — clip generation
- `backend/services/project_service.py` — auth/project validation

These are the main files you will read again and again while working on this project.

---

## 12. What is already working

This project already has these core pieces:

- landing page UI
- login/signup screens
- project creation flow
- URL-based processing flow
- AI video analysis
- automatic clip extraction
- progress streaming
- clip display page
- Supabase integration for storage and auth

So the core MVP is present and functionality


## 13. What is still incomplete or limited

This project is not fully production-ready yet. A few things are intentionally simplified or left unfinished.

### 1) Upload authentication handoff needs attention
Project-backed upload processing exists in `/upload-video`. The selected file stays in React context and is lost on reload. Landing URL submissions persist a pending URL and resume at New Project after login; upload submissions do not record equivalent navigation intent, so login normally falls back to Projects. A focused handoff fix should accompany later input work.

### 2) Project history depends on deployed media infrastructure
`DashboardProjects.tsx` loads completed projects, thumbnail access, and deletion controls. Deployment requirements and historical verification are described in `PROJECT_MEDIA_MILESTONE.md`; referenced migration/checker artifacts are missing here.

### 3) Only YouTube links are supported for now
The platform validation currently only recognizes YouTube.

### 4) Google login button is present but not actually connected
This is just a UI placeholder.

### 5) The downloader has a fragile assumption
It relies on a specific structure from `yt_dlp`, so it may break if the response changes.

These are not necessarily bad; they are common MVP limitations.

---

## 14. The real processing flow, step by step

This is the most important part for understanding the app.

### Step-by-step summary

1. User logs in.
2. User creates a project.
3. The frontend sends a POST request to `/process-url`.
4. Backend validates the user token and project ownership.
5. Backend creates a temporary storage folder.
6. It downloads the video with `yt_dlp`.
7. It converts the video using `ffmpeg`.
8. It uploads the video to Gemini for analysis.
9. Gemini returns candidate moments with times and reasons.
10. Backend cuts each relevant segment with `moviepy`.
11. Each clip is uploaded to Supabase storage.
12. The frontend gets the final clip list and shows the results.

That is the full life cycle of a processing request.

---

## 15. The most important technical tools used

### React + TypeScript
Used for the full frontend experience.

### Vite
Used to run and build the frontend app.

### FastAPI
Used to expose API routes and handle HTTP requests.

### Supabase
Used for auth and storage.

### Gemini
Used to detect the best moments in a video.

### yt-dlp
Used to fetch the video from a URL.

### ffmpeg
Used to prepare the video file for editing.

### moviepy
Used to crop and export the final short clips.

---

## 16. Setup instructions

### Frontend setup

Open the `frontend` folder and run:

```bash
npm install
npm run dev
```

This starts the frontend development server.

### Backend setup

Open the `backend` folder and run:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

On Windows, activation is usually:

```bash
.venv\Scripts\activate
```

---

## 17. Environment variables you need

The app expects these values to exist in environment files:

### Frontend

- `VITE_SUPABASE_URL`
- `VITE_SUPABASE_ANON_KEY`
- `VITE_API_BASE_URL` (optional if default is used)

### Backend

- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`
- `GEMINI_API_KEY`

Do not commit real secrets to Git.

---

## 18. Good beginner checklist

If you are new to the project, this is the best order to learn it:

1. Read `frontend/src/App.tsx`
2. Read `frontend/src/context/CliprolContext.tsx`
3. Read `frontend/src/pages/ProcessingPage.tsx`
4. Read `backend/main.py`
5. Read `backend/routes/processing.py`
6. Read `backend/services/processing_service.py`
7. Read `backend/detector/detector.py`
8. Read `backend/downloader/downloader.py`
9. Read `backend/editor/editor.py`
10. Read `frontend/src/lib/supabase/*.ts`

This sequence explains the app from top to bottom in a practical way.

---

## 19. Best way to think about this project

A simple mental model is:

- The frontend is the user-facing control panel.
- The backend is the job runner.
- Gemini is the editor that picks the best moments.
- ffmpeg and moviepy are the actual video tools.
- Supabase is the storage and auth platform.

Once you understand this model, the code becomes much easier to follow.

---

## 20. Final summary

Cliprol is a content repurposing platform for creators whose current core implementation is intelligent clipping.

It takes a long video, finds the exciting moments, cuts them into short clips, and presents them to the user.

The project is a good example of a full-stack MVP built using:

- React for the frontend
- FastAPI for the backend
- Supabase for auth and storage
- Gemini for AI analysis
- ffmpeg + moviepy for video editing

It is a strong project for a new developer because the architecture is clear, and the main processing flow is easy to follow once you know the key files.

If you are starting fresh, do not try to understand every line at once. First understand the flow:

User input -> project creation -> backend processing -> AI analysis -> clip generation -> result page

That is the heart of the app.

## 21. Hero implementation (2026-10-09)

The approved scope is Header + Hero + functional input + HeroTransformation. Lower-page composition is deferred; existing lower components were not redesigned or restored in this pass. Existing auth, project creation, processing, dashboard, persisted results, and backend files were not changed in this pass. Earlier working-tree changes are separate from this hero iteration.

### Component ownership

- App retains route/header ownership. Header uses the independently replaceable temporary LogoMark, How it works / Use cases / FAQ anchors, session-aware Sign in / Dashboard, and Get started.
- LandingPage composes Hero, the real InputSection, and HeroTransformation inside the same hero section. It does not own animation or processing state.
- Hero uses the approved headline/subhead with neutral typography and no marketing eyebrow.
- InputSection retains existing shared validation, URL/upload selection, navigation, and onProcess delegation. This pass refines its existing CSS without changing its behavior or authentication helpers.
- HeroTransformation owns the unframed spatial demonstration. It has automatic cycling and one pause/resume control, with no visible scenario selector, stage headings, caption grid, or capability note. A screen-reader description explains the visual example without repeated live announcements.
- SourcePreview retains one source image element per scenario through every phase; its transform changes the source into the landscape result. It owns the attached MomentTimeline.
- MomentTimeline displays two illustrative normalized moment positions. No invented source duration, timestamps, percentage progress, or actual-analysis claims are rendered.
- OutputFan renders only the two portrait images, each linked to a moment ID. It does not duplicate the landscape source.
- ScenarioMedia owns intrinsic dimensions, loading priority, accessible descriptions, and a truthful unavailable-image fallback. The supplied assets are stills, so no marketing video playback controls are created.
- useHeroSequence owns phases, remaining-time pause/resume, viewport/tab visibility, reduced motion, and media preparation. CSS handles transforms/opacity; React is not updated every frame.
- heroScenarios.ts contains exactly Gaming, Podcast, and Coaching in that order. Each has one original and two portrait clips. game-clip3.png remains unused by owner instruction; game-original.png retains its baked-in player controls by owner instruction.

### Timing and rendering

| Time | Phase |
| --- | --- |
| 0?0.3 s | Source settles immediately |
| 0.3?1.0 s | Two timeline markers appear sequentially |
| 1.0?2.4 s | Portraits emerge; persistent source moves to landscape-result position |
| 2.4?5.4 s | Completed result holds |
| 5.4?6.1 s | Composition exits, then the next source enters |

The loop is 6.1 seconds per scenario. CSS event timing comes from heroTiming, derived from the same phase durations as the hook. Pause/visibility changes preserve remaining phase time and pause CSS animations. Images are prepared before timing starts; image failure permits a fallback rather than stalling the cycle. The next scenario is prepared during the result hold, rather than loading all nine images on entry.

Desktop places portraits around the landscape source. Tablet adjusts sizes/travel. Mobile places the persistent landscape above the two portraits and uses matching origin positions. Reduced motion renders the full result, retains a static moment timeline, and disables cycling and the unnecessary pause control. Stage dimensions reserve space throughout the loop.

### Media

Supplied PNGs remain untouched in frontend/src/assets/reference. Nine WebP derivatives preserve the full dimensions and framing under frontend/public/media/landing/{gaming,podcast,coaching}/{source,clip-1,clip-2}.webp. Total derivative size is 883,680 bytes, versus 17,458,197 bytes for the nine selected originals. The Opus screen recording and unused game-clip3.png are not imported or served as marketing assets. Replacement mapping/dimensions are documented in frontend/public/media/landing/README.md.

### Validation actually executed

- 24 focused tests passed across four test files: input behavior, auth destination/upload intent, animation timing/DOM continuity, pause/resume, visibility, reduced motion, preparation order, and media fallback.
- Type checking passed. Production build passed, with the existing application bundle warning above 500 kB.
- Scoped lint passed for hero/header/input/composition and tests. Full-project lint still has the pre-existing react-refresh/only-export-components issue in CliprolContext.tsx; this pass does not refactor that context.
- Built-site headless Edge checks passed at 1440?900, 1280?800, 820?1180, 390?844, and 320?740: all result images fit in the first viewport, no horizontal overflow, neutral headline, no stage frame, and completed reduced-motion presentation.
- Edge verified source node identity, completion by 2.4 seconds, pause/resume, Gaming ? Podcast ? Coaching cycling, keyboard menu dismissal, and Get started input focus. No runtime exceptions were observed. Screenshots, including hidden-copy examples, are in frontend/node_modules/.cache/landing-review.
- Live backend processing and real-account authentication were not exercised; shared input behavior was verified with focused tests. Historical milestone test counts are not reported as this checkout's validation.

### Files changed in this hero iteration

- frontend/src/components/landing/HeroTransformation.tsx
- frontend/src/components/landing/SourcePreview.tsx
- frontend/src/components/landing/MomentTimeline.tsx
- frontend/src/components/landing/OutputFan.tsx
- frontend/src/components/landing/ScenarioMedia.tsx
- frontend/src/components/landing/useHeroSequence.ts
- frontend/src/components/landing/heroScenarios.ts
- frontend/src/pages/LandingPage.tsx
- frontend/src/index.css
- frontend/tests/hero-transformation.test.tsx
- frontend/tests/marketing-media.test.tsx
- frontend/scripts/verify-landing.mjs
- frontend/public/media/landing/README.md
- Cliprol_Product_Vision.md
- PROJECT_TECHNICAL_REPORT.md

Created media files: frontend/public/media/landing/gaming/source.webp, gaming/clip-1.webp, gaming/clip-2.webp; frontend/public/media/landing/podcast/source.webp, podcast/clip-1.webp, podcast/clip-2.webp; frontend/public/media/landing/coaching/source.webp, coaching/clip-1.webp, coaching/clip-2.webp. Paths abbreviated after each scenario share its preceding directory.

Header.tsx, Hero.tsx, LogoMark.tsx, and InputSection.tsx markup from earlier approved work was retained; this iteration refined their presentation through index.css. No placeholder scenario assets remain. The isolated LogoMark remains a temporary brand mark.

Stop at this hero pass for owner browser review. No deployment or lower-page redesign is included.

## 22. Moment showcase (2026-10-09)

WhyCliprol now renders an automatic image-and-reason composition instead of the previous heading, marketing paragraphs, and feature cards. momentExamples.ts owns the asset descriptions and illustrative reasons. ScenarioMedia is reused for intrinsic dimensions, lazy loading, and the unavailable-image fallback; the hero sequence and functional flows are unchanged.

The owner corrected the initial third-asset mapping: the final loop is Gaming (game-clip1.png / Double Kill), female podcaster (lady-podcast.png), male podcast reaction (guy-react.png). The standing coach is excluded from this section. Each image was visually inspected. Reasons reference visible action/gestures and are explicitly labeled illustrative; no transcript or actual detector output is implied.

Each pair holds for 5 seconds, fades out together for 200 ms, and is replaced atomically by the next pair with a 200 ms entrance included in the next hold. One timer drives both image and reason. Remaining time and CSS animation playback are preserved while manually paused, offscreen, or in a hidden tab. A discreet three-segment indicator and accessible pause/resume button accompany the cycle. Reduced motion presents all three image/reason pairs statically without automatic cycling or a redundant pause button. Desktop pairs the portrait and reason horizontally; mobile stacks them.

New WebP derivatives preserve full 941 x 1672 framing using FFmpeg libwebp quality 84: lady-podcast.webp (72,758 bytes) and guy-react.webp (66,064 bytes). Originals remain untouched. Gaming reuses the existing production derivative. No placeholder assets are used.

Files changed in this pass: frontend/src/components/WhyCliprol.tsx, frontend/src/components/landing/momentExamples.ts (new), frontend/src/index.css, frontend/tests/moment-showcase.test.tsx (new), frontend/public/media/landing/showcase/lady-podcast.webp (new), frontend/public/media/landing/showcase/guy-react.webp (new), and PROJECT_TECHNICAL_REPORT.md.

Validation: 27 tests passed across five files, including three new showcase tests for paired sequencing, remaining-time pause/offscreen behavior, and reduced motion. Type checking, production build, and scoped lint passed. The existing application bundle warning above 500 kB remains. Browser visual review of this section is pending; the prior hero browser checks are not claimed as validation of this new section. Stop for owner visual review.

## 23. Remaining landing-page sections (2026-10-09)

The old three-step HowItWorks layout, placeholder previews, and explanatory cards were removed. HowItWorks retains its composition responsibility but now mounts #ready-to-share: one existing female podcast clip remains the same image as a generic mobile shell emerges around it. The one-shot 3.8-second transformation pauses offscreen or in a hidden tab and settles permanently; reduced motion shows the completed context immediately. There is no audio, platform branding, account, engagement data, or publishing action. The phone frame is a marketing illustration of viewing downloaded content, not an implemented distribution integration.

FAQ retains single-item accordion behavior with only the four adoption questions. Answers describe account requirements, device uploads/YouTube links, local-file reselection after reload, variable processing time, and reviewing suggested clips. Buttons now expose expanded state and answer relationships. Introductory paragraphs were removed.

FinalCTA appears immediately before Footer and uses the requested headline and Get Clips action. The action focuses and scrolls to the existing InputSection; it does not submit, process, authenticate, or persist anything independently. Header shares this focus helper and still hides Get started for signed-in users. Header and Footer share navigation anchors to Moments, Ready to share, and FAQ, with home-route prefixes from other pages. Footer retains the Cliprol mark and functional navigation without fabricated legal/social destinations or open-source claims.

Hero and Moment Showcase runtime behavior and media were unchanged. No backend, pipeline, database, dashboard, auth helper, or input-processing code was changed. CSS additions are scoped to the new/revised sections and use centralized colors, radii, spacing, easing, and shadows.

Files changed in this pass:
- frontend/src/components/HowItWorks.tsx
- frontend/src/components/FAQ.tsx
- frontend/src/components/Footer.tsx
- frontend/src/components/Header.tsx
- frontend/src/components/FinalCTA.tsx (new)
- frontend/src/components/landing/landingNavigation.ts (new)
- frontend/src/pages/LandingPage.tsx
- frontend/src/index.css
- frontend/tests/landing-completion.test.tsx (new)
- frontend/scripts/verify-landing.mjs
- PROJECT_TECHNICAL_REPORT.md

Actual validation: 31 tests passed across six files; production build and TypeScript passed. Scoped lint for changed runtime files and new tests passed. Full-project lint failed only on the existing react-refresh/only-export-components error at CliprolContext.tsx:82; that unrelated context was not refactored. The application JS bundle is 505.47 kB, retaining the build warning above 500 kB.

Headless Edge exercised the built site: the source image remains the same node while the completed mobile shell emerges; heading-hidden screenshots show the viewing context without explanatory copy; reduced-motion CSS has no animation; desktop (1440), tablet (820), mobile (390), and small mobile (320) have no horizontal overflow. FAQ disclosure, all header/footer anchor targets, final CTA placement, and shared-input focus passed. Existing hero regressions also passed at five viewport sizes. No runtime exceptions were observed. Screenshots are local under frontend/node_modules/.cache/landing-review, including ready-copy-hidden, ready-{desktop,tablet,mobile,small-mobile}, and final-{desktop,tablet,mobile,small-mobile}. Representative captures were visually inspected.

Limitations: no real-account login or live backend processing was exercised. Tests verify the shared signed-in/signed-out routes and pending URL handoff. Supplied images are still assets; the mobile illustration does not play video or publish it. No new assets or placeholders were introduced. Stop for owner visual review; no deployment is included.

## 24. Landing-page motion refinements

Moment Showcase keeps its existing active clip/reason composition. The actual next asset appears partially behind the main portrait, shadowed and subdued. A 600 ms transition slides/fades the current portrait out while the preview moves into place; the outgoing reason fades with its clip and the next reason is committed with the next active clip. The existing progress and pause controls remain, and a labeled native Next moment button initiates advancement without waiting for the five-second hold. A synchronous transition lock prevents rapid clicks from overlapping. Manual Next while paused completes one transition and retains the paused setting. Small-screen preview overflow is clipped within the section rather than shrinking the main image.

Ready-to-share now keeps all three distinct existing assets mounted in generic viewing shells. The center is dominant; the side clips are scaled and dimmed. After a five-second hold, a 600 ms transform/opacity sequence moves right to center, center to left, and the left clip behind the composition to the right. An accessible pause button controls this automatic rotation. No publishing or engagement features were added.

useClipRotation owns both sections' timer, transition lock, remaining-time pause/resume, viewport/tab visibility, and reduced motion. CSS durations use the exported transition duration. Reduced motion shows all three showcase pairs statically and a static three-clip viewing composition without redundant automatic-playback controls. useSectionEntrances owns one gentle entrance per non-hero section; header entrance and button hover/focus refinements are CSS only. The hero sequence and functional input behavior remain unchanged. No animation dependency or new media asset was introduced.

Files changed: frontend/src/components/WhyCliprol.tsx; frontend/src/components/HowItWorks.tsx; frontend/src/components/landing/useClipRotation.ts (new); frontend/src/components/landing/useSectionEntrances.ts (new); frontend/src/pages/LandingPage.tsx; frontend/src/index.css; frontend/tests/moment-showcase.test.tsx; frontend/scripts/verify-landing.mjs; PROJECT_TECHNICAL_REPORT.md.

Actual checks: 36 tests passed across six files. TypeScript, production build, and scoped lint passed. Focused tests cover preview asset identity, rapid advancement, clip/reason pairing, manual Next while paused, pausing midway through a transition, three persistent ready-to-share images, offscreen/tab visibility, and reduced motion. The build retains the application bundle warning at 507.13 kB. The previously reported full-project lint error in CliprolContext.tsx remains outside this scope.

Headless Edge checked actual upcoming-media advancement under rapid clicks, matching podcast reason, center rotation, persistent ready-to-share image elements, completed viewing shells, reduced motion, existing FAQ/input/navigation regressions, and desktop/tablet/mobile/small-mobile layouts. Representative desktop/mobile screenshots were inspected; the final small-mobile preview check uses document clientWidth to account for the scrollbar. No runtime exceptions were observed. Captures are under frontend/node_modules/.cache/landing-review. No real-account authentication or live backend processing was performed. Stop for visual review.


## 25. Backend Supabase credential separation and startup validation (2026-11-29)

### Context and risk

The backend previously assigned `SUPABASE_PUBLISHABLE_KEY` from the publishable
environment variable, but silently fell back to `SUPABASE_SERVICE_ROLE_KEY`
when the publishable variable was absent. This could cause request-scoped
user clients to use privileged credentials and bypass the intended user-scoped
authorization boundary. The earlier configuration review also found that the
configured service-role variable had been populated with the same public key
used by the frontend.

### Changes made on the isolated security-hardening branch

- Removed the publishable-key-to-service-role fallback.
- Added startup validation for required `SUPABASE_URL`,
  `SUPABASE_SERVICE_ROLE_KEY`, and `SUPABASE_PUBLISHABLE_KEY` variables.
- Added checks that the two key values are not identical.
- Added checks for modern Supabase key prefixes to reject a publishable key in
  the service-role setting and a secret key in the publishable setting.
- Kept the privileged module-level Supabase client for backend-only operations
  and token verification. Request-scoped user clients continue to use the
  publishable key plus the caller's access-token Authorization header.
- Documented the backend environment variables and secret-handling rules in
  `backend/README.md`.

### Files changed

- `backend/supabase_folder/supabase_client.py`
- `backend/README.md`
- `PROJECT_TECHNICAL_REPORT.md`

### Verification status

- GitHub accepted the source-file update on `codex/security-hardening`.
- The branch was created from the then-current `dev` commit
  `8e6ba3999f9ca213748b070951eaeca7f2b49ffc`; neither `main` nor `dev` was
  modified.
- Runtime startup, unit tests, and a live Supabase authentication/storage
  request have not yet been executed in the user's environment. This change is
  therefore recorded as implemented but awaiting local verification.
- The environment must be corrected before startup: `SUPABASE_SERVICE_ROLE_KEY`
  must contain the actual server-only service-role/secret key, and
  `SUPABASE_PUBLISHABLE_KEY` must contain the separate public publishable/anon
  key. Do not share either secret value in chat.

### Audit register update

- F-01 — service-role fallback: implementation hardened; local configuration
  and runtime verification pending.
- F-02 — backend environment validation: required-variable validation added;
  URL/key validity against the live Supabase project remains to be verified.


## 26. Frontend Supabase environment validation (2026-11-29)

### Context

The frontend Supabase client previously used TypeScript type assertions for
`VITE_SUPABASE_URL` and `VITE_SUPABASE_ANON_KEY`. Type assertions do not
validate runtime values, so missing or malformed environment configuration
could reach client initialization without a clear configuration error.

### Changes made

- Added explicit non-empty runtime checks for both required frontend variables.
- Added absolute URL parsing and HTTP/HTTPS protocol validation for
  `VITE_SUPABASE_URL`.
- Kept the browser client on the public publishable/anon key; no privileged key
  is introduced into frontend code.
- Updated `frontend/README.md` to document the validation behavior.

### Files changed

- `frontend/src/lib/supabase/supabaseClient.ts`
- `frontend/README.md`
- `PROJECT_TECHNICAL_REPORT.md`

### Verification status

- Changes were written to the isolated `codex/security-hardening` branch.
- Frontend build, TypeScript, lint, and test commands have not yet been run in
  the user's local environment. The validation is implemented but awaiting
  runtime/build verification.
- Required local configuration remains `VITE_SUPABASE_URL` and
  `VITE_SUPABASE_ANON_KEY` in `frontend/.env`. The key must be publishable/anon,
  never a service-role or secret key.

### Audit register update

- F-04 — frontend Supabase environment validation: implementation added;
  local build/test verification pending.


## 27. Backend video URL allowlist (2026-11-29)

### Finding

The browser restricts input to supported YouTube hosts, but the FastAPI
`ProcessRequest` previously accepted any string URL. A caller could bypass the
frontend and submit arbitrary protocols or hosts to yt-dlp, creating an
unnecessary server-side request forgery (SSRF) and local-resource access
boundary.

### Changes made

- Added a dedicated backend URL validator with an explicit allowlist matching
  the current frontend platform configuration: `youtube.com`,
  `www.youtube.com`, `m.youtube.com`, and `youtu.be`.
- Restricted protocols to HTTP and HTTPS.
- Rejected embedded URL credentials, nonstandard ports, control/whitespace
  characters, unsupported hosts, and links without a video path.
- Wired validation into the Pydantic request model so invalid requests are
  rejected with HTTP 422 before processing starts.
- Added unit tests for allowed hosts and rejected protocol/host/credential/port
  cases.

### Files changed

- `backend/downloader/url_validation.py` (new)
- `backend/routes/processing.py`
- `backend/tests/test_url_validation.py` (new)
- `PROJECT_TECHNICAL_REPORT.md`

### Verification status and limitation

- The code and tests were committed to the isolated security-hardening branch.
- Five focused validator cases passed in an isolated Python harness using the same validator logic (allowed hosts, rejected protocols, rejected lookalike/private hosts, credentials/custom ports, and missing video paths). The repository's backend test suite has not yet been run in the user's environment.
- This is an application-layer allowlist, not a complete network egress
  firewall. Production deployment should also restrict outbound network access
  where feasible. yt-dlp follows redirects and retrieves media from platform
  CDNs, so a hostname allowlist alone is not a substitute for infrastructure
  egress controls.

### Audit register update

- F-05 — backend URL validation / SSRF boundary: application-layer allowlist
  implemented; tests and deployment egress controls remain to be verified.


## 28. Extensible video-source registry (2026-11-29)

### Design correction

The first F-05 implementation embedded YouTube hostnames directly in the
validator. That closed the immediate API validation gap but coupled generic URL
safety rules to one provider and would require editing the validator for each
new platform. The owner clarified that Cliprol must be able to expand beyond
YouTube and other URL-based video sources.

### Revised design

- Moved provider identity into `backend/downloader/sources.py`.
- Introduced a `VideoSource` registry entry containing a stable provider key
  and its explicitly approved hostnames.
- Changed `url_validation.py` to apply provider-agnostic URL safety checks and
  resolve the hostname through the registry.
- Added a test that injects a future provider entry and proves the validator
  accepts it without changing validator logic.
- Kept YouTube as the only currently enabled provider. A provider must be
  explicitly registered before its URLs are accepted.

### Important boundary

Registering a provider makes its URLs eligible for the processing pipeline; it
does not prove that the current yt-dlp extractor supports every provider or
that the provider's terms permit downloading. Before enabling another provider,
verify extractor support, URL patterns, authentication requirements, redirects,
media formats, and legal/terms constraints. If a provider needs different
download behavior, add a provider-specific downloader adapter behind the same
source registry rather than adding branches to the API route.

The hostname registry is an application-level SSRF control, not a complete
network egress firewall. Redirect targets and CDN requests still require
careful handling and deployment-level outbound network restrictions.

### Files changed

- `backend/downloader/sources.py` (new)
- `backend/downloader/url_validation.py`
- `backend/tests/test_url_validation.py`
- `PROJECT_TECHNICAL_REPORT.md`
- `backend/README.md`

### Verification status

- Added a focused test for future-provider registration alongside existing
  malformed URL, unsupported host, credentials, protocol, and port cases.
- The complete repository test suite has not yet been run.

### Audit register update

- F-05 — backend URL validation / SSRF boundary: generic validation now uses a
  provider registry; YouTube remains the only enabled source; tests and
  deployment egress controls remain to be verified.


## 29. Frontend provider registry alignment (2026-11-29)

The frontend previously typed the provider list as a one-member union
(`"youtube"`) and declared it as a `Record` of that type. This made adding a
provider require editing the type and configuration separately.

- Changed the frontend provider configuration to a const registry whose keys
  define the `VideoPlatform` type automatically.
- Kept host matching data-driven, with normalized hostname matching.
- Extended frontend URL checks to reject embedded credentials, custom ports,
  and URLs without a video path, matching the backend's basic policy.
- Added focused frontend tests for supported URLs and unsafe/unsupported cases.
- Documented that frontend configuration is for user experience only; backend
  validation remains authoritative.

The backend and frontend registries are intentionally separate because the
browser must validate locally without relying on an API call. When a provider is
enabled, both registries must be updated together. The backend registry is the
security authority. A future shared provider manifest could remove this
duplication if the project adopts a cross-language configuration format.

Files changed:
- `frontend/src/lib/platforms/platforms.ts`
- `frontend/src/lib/platforms/detectPlatform.ts`
- `frontend/src/lib/platforms/validateUrl.ts`
- `frontend/tests/video-url-validation.test.ts` (new)
- `PROJECT_TECHNICAL_REPORT.md`

Verification: frontend tests were added but have not yet been run. YouTube
remains the only enabled provider; this refactor prepares the extension point
without claiming support for other providers.


## 30. Centralized backend settings and configurable CORS (2026-11-29)

### Findings addressed

- F-02: backend environment validation was previously split between
  `supabase_client.py` and route-level environment reads. It checked for
  missing key variables but did not validate the Supabase URL or reliably
  distinguish legacy JWT roles.
- F-10: `main.py` contained hardcoded development CORS origins.
- Separation of concerns: upload-size configuration was defined in the
  processing HTTP route even though application middleware also consumed it.

### Changes made

- Added `backend/settings.py` as the single backend configuration boundary.
- Centralized required environment lookup, Supabase URL validation, Supabase
  key-type sanity checks, CORS origin parsing, and upload-size parsing.
- Added support for modern Supabase key prefixes and legacy JWT role claims
  (`service_role` and `anon`) as startup configuration checks. JWT claims are
  decoded only for configuration sanity; this is not token authentication.
- Moved CORS origins to `CORS_ORIGINS`, parsed as a comma-separated list of
  exact HTTP(S) origins. The local default is only
  `http://localhost:5173`; production must explicitly configure its frontend
  origin(s).
- Moved upload-size configuration out of the processing route. Both the route
  and middleware now consume the centralized setting.
- Simplified `supabase_client.py` so it consumes validated settings and owns
  only Supabase client construction and token operations.
- Added focused settings tests and documented configuration in the backend
  README.

### Files changed

- `backend/settings.py` (new)
- `backend/supabase_folder/supabase_client.py`
- `backend/main.py`
- `backend/routes/processing.py`
- `backend/tests/test_settings.py` (new)
- `backend/README.md`
- `PROJECT_TECHNICAL_REPORT.md`

### Verification status

- Source and test files were written to the isolated branch.
- Tests have not yet been run in the project environment.
- Production must set `CORS_ORIGINS` to the actual frontend origin(s), and the
  actual backend Supabase credentials must be corrected before startup.
- The legacy JWT role check reads an unverified claim solely to detect obvious
  key mix-ups. Supabase signature verification remains the responsibility of
  Supabase Auth.

### Audit register update

- F-02 — backend environment validation: centralized validation implemented;
  local startup/test verification pending.
- F-10 — configurable CORS: implemented using `CORS_ORIGINS`; deployment
  configuration remains pending.
- Separation of concerns: backend configuration moved out of route and
  application entrypoint literals into `settings.py`.


## 31. Dependency declaration and reproducible test policy (2026-11-29)

### Decision

A repository-wide dependency rule has been established: no new third-party
package may be introduced into application or test code without updating the
appropriate dependency manifest in the same change.

### Backend rule

- Declare every new third-party Python package in
  `backend/requirements.txt` with an explicit pinned version.
- Include packages used only by tests.
- Do not list Python standard-library modules as dependencies.
- Before adding a package, check whether the capability is already available
  from the standard library or an existing direct dependency.
- Prefer direct declaration for packages imported by project code, rather than
  relying on an incidental transitive installation.

### Frontend rule

- Declare runtime packages in `frontend/package.json` under dependencies.
- Declare test/build-only packages under devDependencies.
- Regenerate and commit `frontend/package-lock.json` using npm; do not edit
  lockfile entries manually.

### Verification and reporting

- For backend dependency changes, verify installation from
  `backend/requirements.txt` in a clean environment and run the relevant tests.
- For frontend dependency changes, verify with `npm ci` and run the relevant
  test/build commands.
- Every change report must identify each new package, version, purpose, usage
  location, dependency category, and verification result.

### Current pass review

The recent settings and URL-registry changes use Python standard-library
modules including `base64`, `json`, `os`, `dataclasses`, `urllib.parse`,
and `unittest`. They do not require new third-party packages.
The frontend URL tests use Vitest, which is already declared in
`frontend/package.json` and `frontend/package-lock.json`.
The existing backend dependencies already include `python-dotenv`,
`pydantic`, `fastapi`, and `supabase`, which are used by the current
implementation.

### Files changed

- `backend/README.md`
- `PROJECT_TECHNICAL_REPORT.md`

No dependency manifest changes were necessary in this pass because no new
third-party package was introduced.


## 32. Strict Gemini moment response validation (2026-11-29)

### Finding

The detector previously removed Markdown fences with string replacement and
passed the remaining text directly to `json.loads`. JSON syntax validation
alone does not establish that the result is a non-empty list of usable clip
moments. The processing service then assumed each item had valid `start`,
`end`, and `reason` fields, allowing malformed model output to fail later
during clip rendering.

### Design and separation of concerns

- `detector.py` remains responsible for Gemini upload, polling, prompting,
  generation, and progress events.
- `moment_schema.py` defines the strict Pydantic model for one detected
  moment.
- `moment_validation.py` owns JSON extraction, parsing, schema validation,
  and source-duration checks.
- `test_moment_validation.py` covers the validation boundary independently
  from Gemini and media processing.

### Validation rules

- Response text must be present and contain valid JSON.
- Top-level data must be a non-empty JSON array.
- Every item must contain exactly `start`, `end`, and `reason`.
- Timestamps must be numeric, finite, non-negative, and ordered
  (`start < end`).
- End timestamps must not exceed the source video's measured duration.
- Reasons must be strings containing non-whitespace text.
- If any moment is invalid, the entire response is rejected rather than
  silently dropping items and returning a partial, potentially misleading
  result.
- A single complete Markdown JSON fence is accepted for compatibility;
  arbitrary surrounding prose is not.

The existing clip editor still applies whole-second boundaries and may skip
ranges that become invalid after rounding. This validator does not impose a
minimum 30-second duration; the prompt requests 30–60 second clips when the
source permits, while validation remains focused on safe, structurally valid
time ranges.

### Files changed

- `backend/detector/detector.py`
- `backend/detector/moment_schema.py` (new)
- `backend/detector/moment_validation.py` (new)
- `backend/tests/test_moment_validation.py` (new)
- `PROJECT_TECHNICAL_REPORT.md`

### Dependencies

No new dependency was added. The implementation uses Pydantic already pinned
in `backend/requirements.txt`, plus Python standard-library JSON, regular
expressions, and math functionality.

### Verification status

- GitHub accepted the four implementation/test file changes on
  `codex/security-hardening`.
- Source files have not yet been executed in the user's local environment.
  The new focused unit tests and complete backend suite still need to run.
- No live Gemini request or video-processing job was run as part of this
  change.

### Audit register update

- F-06 — strict Gemini response validation: implemented; focused and full
  backend test execution pending.


## 33. Upload rejection and missing-file lifecycle handling (2026-11-29)

### Finding

The upload route previously required a multipart file at FastAPI validation time and
rejected a known oversized upload before entering the processing service. Both
conditions could leave a project in its provisional `processing` state because
the processing service's failure/finally handler never ran. Uploads without a
known Content-Length were also not bounded while being copied to disk.

### Changes made

- Made the multipart file optional at request parsing so the route can handle
  the missing-file case after authenticating and authorizing the project.
- For an authorized project, a missing file now transitions the project to
  `error` and returns HTTP 422.
- A known oversized upload is closed, transitions the authorized project to
  `error`, and returns HTTP 413.
- Authorization failures close any received upload without changing project
  state.
- Added streaming byte-count enforcement in `save_uploaded_source`; this
  protects requests where the framework cannot provide a trustworthy size
  before processing. The processing service's existing failure/finally path
  marks the project `error` and cleans the job folder and remote project
  artifacts.
- Empty uploads are rejected by the processing service and use the same
  failure cleanup path.
- Kept HTTP response handling in the route and upload copying/size enforcement
  in the processing service.

### Files changed

- `backend/routes/processing.py`
- `backend/services/processing_service.py`
- `backend/tests/test_uploaded_source.py` (new)
- `PROJECT_TECHNICAL_REPORT.md`

### Dependencies

No new dependency. Tests use Python standard-library `unittest`, `tempfile`,
`io`, and `pathlib`.

### Verification status

- GitHub accepted the implementation and test files on
  `codex/security-hardening`; the changed files were read back for review.
- Tests have not yet been executed in the user's local environment.
- Route-level integration tests for missing and oversized multipart requests
  and a full processing lifecycle test remain part of the verification pass.

### Audit register update

- F-07 — missing/oversized/empty upload lifecycle: implemented; focused and
  route-level test execution pending.


## 34. Project history, safe cleanup, password recovery, and processing copy (2026-11-29)

### F-03 — duplicate project operations

- Kept the existing per-project process-local lock as the concurrency guard for
  the current single-process MVP. It rejects a second processing/deletion
  operation for the same project, permits unrelated projects, and releases the
  lock even when an operation raises.
- Added focused unit tests for those three behaviors.
- Documented the deployment constraint: run one backend worker while this
  process-local lock is the concurrency boundary. It does not coordinate
  multiple worker processes; no database claim, heartbeat, scheduler, or new
  dependency was added.

### F-09 — failed and interrupted projects remain accessible

- Removed the completed-only filter from the user's project-history query.
- The dashboard now shows each owned project with its status: Completed,
  Failed, or Processing.
- Failed and interrupted projects can be deleted from the dashboard. The
  backend serializes deletion with processing through the existing per-project
  lock, then uses the existing ownership-checked Storage-first cleanup.
- A project left in `processing` after a process crash is visible and can be
  deleted; this change does not automatically infer that a long-running job
  has failed or restart it. Upload retries still require the user to select
  the source file again because the original upload is not persisted for
  resumption.

### F-08 — password recovery route

- Added a forgot-password page that calls Supabase
  `resetPasswordForEmail` and redirects the email link to
  `/reset-password`.
- Added the reset-password page, which validates matching passwords and calls
  Supabase `updateUser`.
- Registered both routes and changed the login link to client-side navigation.
- Supabase Auth must allow the deployed frontend origin and
  `/reset-password` redirect URL in its URL configuration for email recovery
  to complete.

### F-11 — processing time expectation

- Replaced the fixed “less than a minute” claim with neutral copy explaining
  that processing time depends on video length and source.

### Files changed

- `backend/services/project_operations.py`
- `backend/routes/projects.py`
- `backend/tests/test_project_operations.py` (new)
- `backend/README.md`
- `frontend/src/lib/supabase/project.ts`
- `frontend/src/pages/dashboard/DashboardProjects.tsx`
- `frontend/src/components/ProjectCard.tsx`
- `frontend/src/pages/authpage/ForgotPassword.tsx` (new)
- `frontend/src/pages/authpage/ResetPassword.tsx` (new)
- `frontend/src/App.tsx`
- `frontend/src/pages/authpage/LoginPage.tsx`
- `frontend/src/components/ProcessingState.tsx`
- `PROJECT_TECHNICAL_REPORT.md`

### Dependencies and verification

- No new dependencies were introduced.
- Focused tests were added for the per-project lock. They have not been run
  against the repository in a local Python environment.
- The frontend build, TypeScript check, lint, and tests have not been run.
- Password recovery has not been verified against the live Supabase project's
  email template, SMTP configuration, and allowed redirect URLs.
- GitHub source updates were read back for review. GitHub source editing is not
  equivalent to executing the application or test suite.

### Audit register update

- F-03 — duplicate operations: current single-process lock retained and tested
  in source; runtime tests pending; multi-worker operation remains unsupported.
- F-08 — forgot-password route: request and completion pages implemented;
  live Supabase email/redirect verification pending.
- F-09 — failed/interrupted project visibility and cleanup: implemented;
  local UI/backend integration verification pending; automatic crash-state
  classification is intentionally not included.
- F-11 — unrealistic processing-time message: corrected; visual verification
  pending.

## 35. Gemini long-video input token reduction (2026-11-30)

### Finding

A 59:46 YouTube video downloaded successfully, but Gemini rejected moment
generation with HTTP 400 because the request contained 1,055,242 input tokens,
exceeding the 1,048,576-token limit. The failure occurred after URL extraction,
download, and audio/video merging; it was not a URL-ingestion or file-size
failure.

### Change made

- Kept the original uploaded video and its audio intact.
- Added explicit Gemini VideoMetadata(fps=0.8) to the file-data part sent to
  gemini-2.5-flash, reducing visual frame sampling from the API default of
  1 FPS to 0.8 FPS.
- Kept the existing source-duration measurement, prompt, timestamp validation,
  and clip extraction unchanged. Gemini timestamps continue to use the
  original video timeline.
- Documented the behavior and limitation in backend/README.md.

The change uses the existing pinned google-genai==2.10.0 SDK. Its v2.10.0
type definitions support Part.video_metadata, VideoMetadata.fps, and
FileData; no dependency was added.

### Expected effect and limitation

For the reported video, reducing visual sampling by 20% is expected to bring
the request below the input-token limit, assuming the audio contribution and
other request tokens remain similar. This is an estimate, not a measured
Gemini result. Audio and prompt tokens still count, so unusually audio-heavy
or longer videos may still exceed the limit. The implementation does not
truncate the source or split the video into separate jobs.

### Verification status

- Updated detector.py on the isolated codex/security-hardening branch.
- Confirmed the required video metadata fields exist in the exact pinned
  google-genai v2.10.0 SDK source.
- Updated the backend README and this technical report.
- No live Gemini request or local backend test was run from the GitHub
  integration. The reported 59:46 video must be retried locally to confirm
  the actual token count and moment-detection result.

### Audit register update

- Long-video Gemini input limit: lower visual frame sampling implemented;
  live processing verification pending.

## 36. Gemini timestamp duration precision and diagnostics (2026-12-01)

### Finding

The detector measured source duration with MoviePy at full floating-point precision, but formatted the duration to one decimal place in the Gemini prompt. The validator then compared Gemini's returned end timestamps against the original unrounded duration. This created a possible boundary mismatch: Gemini could follow the rounded duration in the prompt and still return an end value slightly greater than the measured duration.

This mismatch was a plausible cause of the reported failures; the actual returned timestamps were not previously recorded, so it was not confirmed as the sole cause.

### Changes made

- Changed both duration references in the Gemini prompt to use Python's full float representation (`{duration!r}`) so the model receives the same measured value used by validation.
- Improved the out-of-range validation error to report the offending moment number, returned end timestamp, measured source duration, and amount by which the timestamp exceeds it.
- Added focused tests for diagnostic values and the precision-boundary case.
- Kept strict validation intact. No timestamps are clamped, rounded, silently discarded, or accepted outside the measured source duration.

### Files changed

- `backend/detector/detector.py`
- `backend/detector/moment_validation.py`
- `backend/tests/test_moment_validation.py`
- `PROJECT_TECHNICAL_REPORT.md`

### Dependencies and verification

- No dependencies added or changed.
- Changes committed to the isolated `codex/security-hardening` branch.
- Tests have not been executed in the local project environment, and no live Gemini request was made through the GitHub integration.
- Retry the affected upload after pulling the branch. If validation fails again, the new exception will expose the exact discrepancy and let us distinguish a small duration-boundary difference from a materially incorrect model timestamp.

### Product scope

This is a targeted reliability fix to the existing video-ingestion and moment-detection workflow. It does not expand Cliprol's scope or change the product direction defined in `Cliprol_Product_Vision.md`. Work should return to the creator-facing video workspace and its editing/export experience once this processing path is verified.

## 37. Optional local YouTube browser authentication (2026-12-03)

### Finding

The reported YouTube URL was recognized successfully by yt-dlp, but YouTube
refused the download because the video required age verification and the
request had no authenticated session. This was an authentication requirement,
not a URL-validation or generic download-retry failure.

### Changes made

- Connected the existing centralized backend setting
  `YTDLP_COOKIES_FROM_BROWSER` to the yt-dlp downloader.
- When explicitly configured, the downloader passes yt-dlp's
  `cookiesfrombrowser` option using the selected browser. When unset, the
  existing unauthenticated download behavior is unchanged.
- Added settings tests for the unset, supported-browser, and invalid-browser
  cases.
- Documented setup, browser-profile constraints, and credential handling in
  the backend README.

### Separation of concerns

- `settings.py` validates the optional browser setting and owns environment
  configuration.
- `downloader.py` translates that setting into yt-dlp options.
- The processing route and processing service remain unaware of browser
  cookies and authentication-source details.

### Scope and security limits

This is a local-development facility: the backend can only read a browser
profile available to its own operating-system user. It does not provide
per-Cliprol-user authentication for a deployed service. Browser cookies are
sensitive session credentials and must not be committed, logged, or shared.
The change does not bypass YouTube access controls or guarantee access to
private, deleted, region-restricted, or otherwise unavailable content.

### Dependencies and verification

- No dependency was added or changed; the existing pinned yt-dlp installation
  provides the browser-cookie option.
- Added focused configuration tests in
  `backend/tests/test_settings.py`.
- Source changes were committed to the isolated
  `codex/security-hardening` branch.
- Tests have not been run in the user's local environment. Actual retrieval of
  the reported age-restricted video remains unverified and depends on the
  configured browser session and local browser/keyring support.
- No cookie values or browser profile data were accessed or stored by this
  implementation.
