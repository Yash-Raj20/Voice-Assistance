# AI Voice Assistant — Architecture & Setup Plan

## 1. Project Analysis

The application is a **full-stack AI Voice Assistant** with:
- **Mobile Frontend**: Expo / React Native (iOS + Android)
- **Python Backend**: FastAPI + MongoDB Atlas + Redis
- **AI Layer**: OpenAI (GPT-5.5, Whisper, TTS) + LangChain + LangGraph

### Note on Docs Folder
The `/docs` folder referenced in the instructions does not exist in the workspace yet. All architectural decisions are derived directly from the project requirements provided in the prompt.

---

## 2. Complete Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   Mobile Client (Expo)                  │
│  Expo Router ─ NativeWind ─ Zustand ─ TanStack Query   │
│         SQLite (offline) ─ AsyncStorage (tokens)       │
└──────────────────────┬──────────────────────────────────┘
                       │ HTTPS / REST + WebSocket
┌──────────────────────▼──────────────────────────────────┐
│               FastAPI Backend (Python 3.13)             │
│  Auth (JWT) ─ API v1 ─ Middleware ─ Error Handling     │
│         Dependency Injection ─ OpenAPI/Swagger         │
└───────┬────────────────┬────────────────┬───────────────┘
        │                │                │
┌───────▼───────┐ ┌──────▼──────┐ ┌──────▼──────────────┐
│ MongoDB Atlas │ │    Redis    │ │   OpenAI API Layer   │
│  Beanie ODM   │ │  (Cache +  │ │ GPT-5.5 / Whisper /  │
│  Motor (async)│ │  Sessions) │ │ TTS / LangChain      │
└───────────────┘ └─────────────┘ └──────────────────────┘
```

### Frontend Architecture (Feature-Based Clean Architecture)

```
src/
├── features/           # Domain-driven feature modules
│   ├── auth/           # Login, register, token management
│   ├── voice/          # Voice recording, STT, TTS playback
│   ├── chat/           # Conversation UI, message history
│   ├── home/           # Dashboard / home screen
│   └── settings/       # User preferences, profile
├── components/         # Shared, reusable UI components
├── hooks/              # Shared custom hooks
├── services/           # API clients, external integrations
├── store/              # Zustand global state slices
├── navigation/         # Expo Router layouts + guards
├── providers/          # React Context providers (Theme, Query, etc.)
├── constants/          # App-wide constants (colors, sizes, keys)
├── utils/              # Pure utility functions
├── types/              # TypeScript interfaces and types
└── assets/             # Images, fonts, icons
```

### Backend Architecture (Clean Architecture + DDD)

```
app/
├── api/                # HTTP layer — routes, controllers
│   └── v1/             # Versioned API endpoints
├── core/               # App bootstrap, settings, lifecycle
├── config/             # Environment config (Pydantic Settings)
├── database/           # MongoDB + Redis connection managers
├── models/             # Beanie document models (DB schema)
├── schemas/            # Pydantic I/O schemas (request/response)
├── repositories/       # Data access layer (CRUD abstractions)
├── services/           # Business logic layer
├── dependencies/       # FastAPI dependency injection providers
├── middleware/          # CORS, logging, rate-limit middleware
├── auth/               # JWT creation, validation, OAuth helpers
├── ai/                 # LangChain agents, GPT chain orchestration
├── voice/              # Whisper STT, TTS pipeline
├── memory/             # Conversation memory (Redis + Mongo)
├── notifications/      # Push notification dispatch
└── utils/              # Shared utilities (logging, helpers)
```

---

## 3. Complete Folder Structure

### Frontend: `voice-assistant-mobile/`

```
voice-assistant-mobile/
├── .env.local
├── .env.example
├── .eslintrc.js
├── .prettierrc
├── .husky/
│   ├── pre-commit
│   └── commit-msg
├── .lintstagedrc.js
├── app.json
├── babel.config.js
├── tsconfig.json
├── metro.config.js
├── tailwind.config.js
├── package.json
└── src/
    ├── app/                    # Expo Router file-based routing
    │   ├── _layout.tsx         # Root layout (providers wrap)
    │   ├── index.tsx           # Redirect to /home or /auth
    │   ├── (auth)/
    │   │   ├── _layout.tsx
    │   │   ├── login.tsx
    │   │   └── register.tsx
    │   └── (app)/
    │       ├── _layout.tsx     # Tab layout
    │       ├── home.tsx
    │       ├── voice.tsx
    │       ├── chat/
    │       │   ├── index.tsx
    │       │   └── [id].tsx
    │       └── settings.tsx
    ├── features/
    │   ├── auth/
    │   │   ├── components/
    │   │   ├── hooks/
    │   │   ├── services/
    │   │   ├── store/
    │   │   ├── types/
    │   │   └── utils/
    │   ├── voice/
    │   │   ├── components/
    │   │   ├── hooks/
    │   │   ├── services/
    │   │   ├── store/
    │   │   ├── types/
    │   │   └── utils/
    │   ├── chat/
    │   │   ├── components/
    │   │   ├── hooks/
    │   │   ├── services/
    │   │   ├── store/
    │   │   ├── types/
    │   │   └── utils/
    │   ├── home/
    │   │   ├── components/
    │   │   ├── hooks/
    │   │   └── types/
    │   └── settings/
    │       ├── components/
    │       ├── hooks/
    │       └── types/
    ├── components/
    │   ├── ui/
    │   │   ├── Button.tsx
    │   │   ├── Input.tsx
    │   │   ├── Card.tsx
    │   │   ├── Avatar.tsx
    │   │   ├── Badge.tsx
    │   │   ├── Spinner.tsx
    │   │   ├── Modal.tsx
    │   │   └── Toast.tsx
    │   └── layout/
    │       ├── SafeArea.tsx
    │       ├── Header.tsx
    │       └── ScreenWrapper.tsx
    ├── hooks/
    │   ├── useAuth.ts
    │   ├── useTheme.ts
    │   ├── useDebounce.ts
    │   └── useAppState.ts
    ├── services/
    │   ├── api/
    │   │   ├── client.ts       # Axios instance with interceptors
    │   │   ├── auth.ts
    │   │   ├── chat.ts
    │   │   └── voice.ts
    │   └── storage/
    │       ├── asyncStorage.ts
    │       └── sqlite.ts
    ├── store/
    │   ├── index.ts            # Zustand store root
    │   ├── authStore.ts
    │   ├── chatStore.ts
    │   └── settingsStore.ts
    ├── providers/
    │   ├── QueryProvider.tsx
    │   ├── ThemeProvider.tsx
    │   └── NotificationProvider.tsx
    ├── constants/
    │   ├── colors.ts
    │   ├── typography.ts
    │   ├── spacing.ts
    │   ├── config.ts
    │   └── keys.ts
    ├── utils/
    │   ├── format.ts
    │   ├── validation.ts
    │   ├── logger.ts
    │   └── audio.ts
    ├── types/
    │   ├── api.ts
    │   ├── auth.ts
    │   ├── chat.ts
    │   ├── voice.ts
    │   └── navigation.ts
    └── assets/
        ├── fonts/
        ├── images/
        └── icons/
```

### Backend: `voice-assistant-backend/`

```
voice-assistant-backend/
├── .env
├── .env.example
├── pyproject.toml
├── requirements.txt
├── Makefile
├── README.md
├── main.py                     # Entrypoint
└── app/
    ├── __init__.py
    ├── api/
    │   ├── __init__.py
    │   └── v1/
    │       ├── __init__.py
    │       ├── router.py       # Aggregates all v1 routes
    │       ├── auth.py
    │       ├── chat.py
    │       ├── voice.py
    │       ├── memory.py
    │       └── health.py
    ├── core/
    │   ├── __init__.py
    │   ├── app.py              # FastAPI app factory
    │   ├── events.py           # Startup/shutdown lifecycle
    │   └── logging.py          # Structured logging setup
    ├── config/
    │   ├── __init__.py
    │   └── settings.py         # Pydantic BaseSettings
    ├── database/
    │   ├── __init__.py
    │   ├── mongodb.py          # Beanie + Motor init
    │   └── redis.py            # Redis connection pool
    ├── models/
    │   ├── __init__.py
    │   ├── user.py
    │   ├── conversation.py
    │   ├── message.py
    │   └── session.py
    ├── schemas/
    │   ├── __init__.py
    │   ├── auth.py
    │   ├── chat.py
    │   ├── voice.py
    │   └── common.py
    ├── repositories/
    │   ├── __init__.py
    │   ├── base.py
    │   ├── user_repo.py
    │   ├── conversation_repo.py
    │   └── message_repo.py
    ├── services/
    │   ├── __init__.py
    │   ├── auth_service.py
    │   ├── chat_service.py
    │   ├── voice_service.py
    │   └── notification_service.py
    ├── dependencies/
    │   ├── __init__.py
    │   ├── auth.py
    │   └── common.py
    ├── middleware/
    │   ├── __init__.py
    │   ├── cors.py
    │   ├── logging.py
    │   └── rate_limit.py
    ├── auth/
    │   ├── __init__.py
    │   ├── jwt.py
    │   ├── password.py
    │   └── bearer.py
    ├── ai/
    │   ├── __init__.py
    │   ├── agent.py            # LangGraph agent orchestrator
    │   ├── chains.py           # LangChain chain definitions
    │   ├── prompts.py          # System prompts & templates
    │   └── tools.py            # Agent tool definitions
    ├── voice/
    │   ├── __init__.py
    │   ├── stt.py              # Whisper STT pipeline
    │   └── tts.py              # OpenAI TTS pipeline
    ├── memory/
    │   ├── __init__.py
    │   ├── conversation_memory.py
    │   └── redis_memory.py
    ├── notifications/
    │   ├── __init__.py
    │   └── push.py
    └── utils/
        ├── __init__.py
        ├── helpers.py
        └── validators.py
```

---

## 4. Complete Dependency List

### Frontend (`package.json`)

**Core**
- `expo` ~53.x
- `expo-router` ~4.x
- `react-native` 0.79.x
- `react` 19.x
- `typescript` ^5.8

**Styling**
- `nativewind` ^4.x
- `tailwindcss` ^3.4
- `react-native-css-interop`

**State & Data**
- `zustand` ^5.x
- `@tanstack/react-query` ^5.x
- `react-hook-form` ^7.x
- `zod` ^3.x
- `@hookform/resolvers` ^3.x

**Navigation**
- `expo-router` (included above)
- `react-native-screens`
- `react-native-safe-area-context`

**Animations & Gestures**
- `react-native-reanimated` ^3.x
- `react-native-gesture-handler` ^2.x

**Storage**
- `expo-sqlite` ^15.x
- `@react-native-async-storage/async-storage` ^2.x

**Notifications**
- `expo-notifications` ^0.31.x
- `expo-device`

**Audio / Voice**
- `expo-audio` ^0.4.x (record + playback)
- `expo-file-system` ^18.x

**Networking**
- `axios` ^1.9
- `@tanstack/react-query` (above)

**Fonts & Icons**
- `expo-font` ^13.x
- `@expo-google-fonts/inter` ^0.2
- `@expo/vector-icons` ^14.x

**Dev Tools**
- `eslint` ^9.x
- `prettier` ^3.x
- `husky` ^9.x
- `lint-staged` ^15.x
- `@typescript-eslint/eslint-plugin` ^8.x
- `eslint-plugin-react` ^7.x
- `eslint-plugin-react-native` ^4.x
- `babel-plugin-module-resolver` ^5.x

### Backend (`requirements.txt`)

**Core**
- `fastapi==0.115.x`
- `uvicorn[standard]==0.34.x`
- `python-dotenv==1.0.x`

**Data / Validation**
- `pydantic==2.11.x`
- `pydantic-settings==2.9.x`

**Database**
- `beanie==1.29.x`
- `motor==3.7.x`
- `redis[asyncio]==6.2.x`

**Authentication**
- `python-jose[cryptography]==3.3.x`
- `passlib[bcrypt]==1.7.x`
- `python-multipart==0.0.20`

**AI**
- `openai==1.91.x`
- `langchain==0.3.x`
- `langchain-openai==0.3.x`
- `langgraph==0.5.x`

**Utils**
- `httpx==0.28.x`
- `aiofiles==24.x`
- `structlog==25.x`

**Dev**
- `ruff==0.11.x`
- `mypy==1.16.x`
- `pytest==8.x`
- `pytest-asyncio==1.x`
- `httpx` (above, used for test client)

---

## 5. Setup Commands

### Frontend
```bash
# 1. Create Expo project
npx create-expo-app@latest voice-assistant-mobile --template blank-typescript

# 2. Install core dependencies
cd voice-assistant-mobile
npx expo install expo-router react-native-screens react-native-safe-area-context

# 3. Install NativeWind
npm install nativewind tailwindcss react-native-css-interop
npx tailwindcss init

# 4. Install state/data layer
npm install zustand @tanstack/react-query react-hook-form zod @hookform/resolvers

# 5. Install animations & gestures
npx expo install react-native-reanimated react-native-gesture-handler

# 6. Install storage
npx expo install expo-sqlite @react-native-async-storage/async-storage

# 7. Install notifications & audio
npx expo install expo-notifications expo-device expo-audio expo-file-system

# 8. Install fonts & icons
npx expo install expo-font @expo-google-fonts/inter
npm install @expo/vector-icons

# 9. Install networking
npm install axios

# 10. Install dev tooling
npm install -D eslint prettier husky lint-staged \
  @typescript-eslint/eslint-plugin @typescript-eslint/parser \
  eslint-plugin-react eslint-plugin-react-native \
  babel-plugin-module-resolver

# 11. Setup Husky
npx husky init
```

### Backend
```bash
# 1. Create project directory
mkdir voice-assistant-backend && cd voice-assistant-backend

# 2. Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows

# 3. Install dependencies
pip install fastapi "uvicorn[standard]" python-dotenv \
  pydantic "pydantic-settings" \
  beanie motor "redis[asyncio]" \
  "python-jose[cryptography]" "passlib[bcrypt]" python-multipart \
  openai langchain langchain-openai langgraph \
  httpx aiofiles structlog

# 4. Install dev tools
pip install ruff mypy pytest pytest-asyncio

# 5. Initialize git
git init
```

---

## 6. Architecture Decisions

### Why Feature-Based Architecture?
Groups all related code (components, hooks, services, types) per domain feature. Scales well — adding a new feature doesn't pollute shared directories. Each feature is self-contained and independently testable.

### Why Zustand over Redux?
Redux adds boilerplate for simple state. Zustand is minimal, TypeScript-first, supports middleware (persist, devtools), and composes cleanly with TanStack Query (server state) keeping client/server state separation clean.

### Why TanStack Query?
Handles server state lifecycle (loading, caching, refetching, invalidation). Zustand handles UI/client state. This prevents mixing concerns.

### Why Beanie ODM?
Beanie is async-native (built on Motor) and provides Pydantic-integrated document models — single type system for DB models and API schemas, reducing duplication.

### Why Redis?
- Session token blacklisting (logout invalidation)
- Conversation memory caching (fast LangChain memory retrieval)
- Rate limiting counters

### Why LangGraph?
Enables stateful, cyclical AI agent workflows — essential for a voice assistant that needs multi-turn reasoning, tool use, and conditional branching beyond simple chain execution.

### Clean Architecture Layers
```
API Layer         → Receives HTTP, validates with schemas, delegates
Service Layer     → Business logic, orchestrates AI + DB
Repository Layer  → Data access only, no business logic
Model Layer       → DB document definitions
Schema Layer      → I/O contracts (Pydantic)
```

---

## 7. Status

- [ ] Frontend project created
- [ ] Backend project created  
- [ ] Dependencies installed
- [ ] Configurations written
- [ ] Environment variables set
- [ ] Dev environment verified

**Awaiting approval to begin Phase 1 (Core Feature Implementation)**
