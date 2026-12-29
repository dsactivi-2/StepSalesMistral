#!/usr/bin/env bash
#
# Setup-Wizard für den Stellenanzeigen-Telesales-Agent.
# Erklärt in Stage 1, was der Agent kann, und führt dann durch das Setup:
# Voraussetzungen, LiveKit-Cloud-Anmeldung, Credentials, Installation, Tests.
#
# Everything above the "STAGES" marker is the wizard library: do not hand-edit
# it. Author the per-step stages below the marker.

set -euo pipefail

# ──────────────────────────────────────────────────────────────────────────
# Wizard library: delightful, consistent UX, identical across every wizard.
# ──────────────────────────────────────────────────────────────────────────

if [[ -t 1 ]] && command -v tput >/dev/null 2>&1 && [[ "$(tput colors 2>/dev/null || echo 0)" -ge 8 ]]; then
  BOLD=$(tput bold); DIM=$(tput dim); RESET=$(tput sgr0)
  BLUE=$(tput setaf 4); GREEN=$(tput setaf 2); YELLOW=$(tput setaf 3); RED=$(tput setaf 1)
else
  BOLD=""; DIM=""; RESET=""; BLUE=""; GREEN=""; YELLOW=""; RED=""
fi

# Author sets this at the top of the stages section.
TOTAL_STAGES=0

_STAGE_INDEX=0
ENV_FILE="${ENV_FILE:-.env}"
WRITTEN_ENV=()    # KEYs written to ENV_FILE this run
WRITTEN_SECRET=() # secret NAMEs set this run
SKIPPED=()        # things we couldn't do (e.g. gh missing)

# _clear wipes the terminal so only the current step is on screen. No-op when
# output isn't a terminal, so piped logs stay readable.
_clear() {
  [[ -t 1 ]] || return 0
  if command -v tput >/dev/null 2>&1; then tput clear; else printf '\033[2J\033[3J\033[H'; fi
}

# banner "Title" shows the opening frame: what this wizard does.
banner() {
  _clear
  printf '\n%s%s  %s%s\n' "$BOLD" "$BLUE" "$1" "$RESET"
  printf '%s  %s stages%s\n\n' "$DIM" "$TOTAL_STAGES" "$RESET"
  printf '%s  You drive the browser; this wizard tells you exactly what to do and\n' "$DIM"
  printf '  captures the values you copy back. Stop any time with Ctrl-C and re-run\n'
  printf '  later, since it remembers values already saved.%s\n' "$RESET"
  pause "Ready to start?"
}

# stage "Name" clears the screen, then announces a stage and shows progress.
# Clearing keeps only the current step on screen.
stage() {
  _clear
  _STAGE_INDEX=$((_STAGE_INDEX + 1))
  printf '\n%s%s▸ Stage %s/%s · %s%s\n' \
    "$BOLD" "$BLUE" "$_STAGE_INDEX" "$TOTAL_STAGES" "$1" "$RESET"
}

# say "..." prints a plain instruction line.
say()  { printf '  %s\n' "$1"; }
# step "..." is a numbered-feeling action the human takes in the browser.
step() { printf '  %s•%s %s\n' "$BLUE" "$RESET" "$1"; }
note() { printf '  %s%s%s\n' "$DIM" "$1" "$RESET"; }
warn() { printf '  %s⚠ %s%s\n' "$YELLOW" "$1" "$RESET"; }

# open_url URL opens it in the human's browser, cross-platform incl. WSL.
open_url() {
  local url="$1"
  printf '  %s↗ opening%s %s\n' "$GREEN" "$RESET" "$url"
  { if   command -v wslview     >/dev/null 2>&1; then wslview "$url"
    elif command -v explorer.exe >/dev/null 2>&1; then explorer.exe "$url"
    elif command -v xdg-open    >/dev/null 2>&1; then xdg-open "$url"
    elif command -v open        >/dev/null 2>&1; then open "$url"
    else warn "couldn't open a browser; visit it manually: $url"; fi
  } >/dev/null 2>&1 || warn "couldn't open a browser, so visit it manually: $url"
}

# pause "msg" waits for the human to confirm they've done the manual part.
pause() {
  printf '  %s%s%s ' "$DIM" "${1:-Press Enter to continue}" "$RESET"
  read -r _ || true
}

# confirm "question" is a y/N gate; returns success on yes.
confirm() {
  local reply=""
  printf '  %s? %s [y/N] ' "$YELLOW" "$1"
  read -r reply || true
  [[ "$reply" =~ ^[Yy] ]]
}

# _existing KEY: current value of KEY in ENV_FILE, if any.
_existing() {
  [[ -f "$ENV_FILE" ]] || return 1
  local line; line=$(grep -E "^${1}=" "$ENV_FILE" | tail -n1) || return 1
  printf '%s' "${line#*=}"
}

# ask KEY "Prompt" reads a value into $KEY. Offers the existing .env value as
# a default on re-runs (Enter keeps it). Visible input (non-secret).
ask() {
  local key="$1" prompt="$2" current input
  current=$(_existing "$key" || true)
  if [[ -n "$current" ]]; then
    printf '  %s%s%s %s[Enter keeps current]%s ' "$BOLD" "$prompt" "$RESET" "$DIM" "$RESET"
  else
    printf '  %s%s%s ' "$BOLD" "$prompt" "$RESET"
  fi
  read -r input || true
  [[ -z "$input" && -n "$current" ]] && input="$current"
  printf -v "$key" '%s' "$input"
}

# ask_secret KEY "Prompt" is like ask, but input is hidden.
ask_secret() {
  local key="$1" prompt="$2" current input
  current=$(_existing "$key" || true)
  if [[ -n "$current" ]]; then
    printf '  %s%s%s %s[Enter keeps current]%s ' "$BOLD" "$prompt" "$RESET" "$DIM" "$RESET"
  else
    printf '  %s%s%s ' "$BOLD" "$prompt" "$RESET"
  fi
  read -rs input || true
  printf '\n'
  [[ -z "$input" && -n "$current" ]] && input="$current"
  printf -v "$key" '%s' "$input"
}

# write_env KEY VALUE upserts KEY=VALUE into ENV_FILE (creates it; replaces
# any existing line). Idempotent.
write_env() {
  local key="$1" value="$2" tmp
  touch "$ENV_FILE"
  tmp=$(mktemp)
  grep -vE "^${key}=" "$ENV_FILE" > "$tmp" || true
  printf '%s=%s\n' "$key" "$value" >> "$tmp"
  mv "$tmp" "$ENV_FILE"
  WRITTEN_ENV+=("$key")
  printf '  %s✓ wrote%s %s → %s\n' "$GREEN" "$RESET" "$key" "$ENV_FILE"
}

# set_secret NAME VALUE sets a GitHub Actions repo secret via gh. Falls back
# to a warning (and records it) if gh is unavailable or unauthenticated.
set_secret() {
  local name="$1" value="$2"
  if command -v gh >/dev/null 2>&1 && gh auth status >/dev/null 2>&1; then
    if printf '%s' "$value" | gh secret set "$name" >/dev/null 2>&1; then
      WRITTEN_SECRET+=("$name")
      printf '  %s✓ set%s GitHub secret %s\n' "$GREEN" "$RESET" "$name"
      return
    fi
  fi
  SKIPPED+=("GitHub secret $name (set it manually: gh secret set $name)")
  warn "skipped GitHub secret $name: gh not ready; set it later"
}

# set_var NAME VALUE sets a GitHub Actions repo variable (non-secret).
set_var() {
  local name="$1" value="$2"
  if command -v gh >/dev/null 2>&1 && gh auth status >/dev/null 2>&1; then
    if gh variable set "$name" --body "$value" >/dev/null 2>&1; then
      printf '  %s✓ set%s GitHub variable %s\n' "$GREEN" "$RESET" "$name"
      return
    fi
  fi
  SKIPPED+=("GitHub variable $name")
  warn "skipped GitHub variable $name, gh not ready; set it later"
}

# finish clears, then shows a closing summary of everything configured.
finish() {
  _clear
  printf '\n%s%s  ✓ Setup complete%s\n' "$BOLD" "$GREEN" "$RESET"
  (( ${#WRITTEN_ENV[@]} ))    && note "wrote ${#WRITTEN_ENV[@]} value(s) to $ENV_FILE: ${WRITTEN_ENV[*]}"
  (( ${#WRITTEN_SECRET[@]} )) && note "set ${#WRITTEN_SECRET[@]} GitHub secret(s): ${WRITTEN_SECRET[*]}"
  if (( ${#SKIPPED[@]} )); then
    printf '\n'; warn "still to do by hand:"
    for s in "${SKIPPED[@]}"; do note "  - $s"; done
  fi
  printf '\n'
}

# ──────────────────────────────────────────────────────────────────────────
# STAGES: author this section. One stage() per step the human takes.
# Replace the example below. Set TOTAL_STAGES to match the stages you write.
# ──────────────────────────────────────────────────────────────────────────

TOTAL_STAGES=6

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"
ENV_FILE="$PROJECT_ROOT/.env"

banner "Stellenanzeigen-Telesales Agent — Setup"

# ── Stage 1: Was der Agent kann (Use Cases) ───────────────────────────────
stage "Was dieser Agent kann"
say "Der Agent ist ein Outbound-Voice-Agent (Deutsch), der Firmen anruft"
say "und Stellenanzeigen-Pakete verkauft. Er kann:"
say ""
say "  • Begrüßen mit KI-Pflichtansage (\"Ich bin ein KI-Assistent und kein Mensch.\")"
say "  • Vor jedem Verkauf die Do-Not-Call-Sperrliste prüfen"
say "  • Qualifizieren: gesuchte Positionen, Stellenanzahl, Ansprechpartner"
say "  • Bei Interesse an einen Verkaufsagenten übergeben (Handoff)"
say "  • Pakete pitchen — nur mit Katalog-Fakten (Stub: 299 / 799 / 1490 EUR)"
say "  • Rückruftermine buchen — zweistufig, erst nach ausdrücklicher Zustimmung"
say "  • Angebote per E-Mail versenden (nach Zustimmung, mit Validierung)"
say "  • An einen Menschen übergeben, wenn der Anrufer das will"
say "  • Das Gesprächsergebnis protokollieren"
say ""
say "Technik: LiveKit Agents + GPT-Live (openai/gpt-live-1.1) via LiveKit Inference."
say "Module:  core.py (Logik) · tools.py (Werkzeuge) · agents.py (Flow)"
say "         prompts.py (Texte) · state.py (Zustand) · main.py (Entrypoint)"
say "Tests:   tests/test_core.py (Logik) · tests/agent/ (Turn-Tests) · scenarios.yaml"
pause "Weiter mit Enter …"

# ── Stage 2: Voraussetzungen ──────────────────────────────────────────────
stage "Voraussetzungen prüfen"
missing=0
for cmd in uv lk python3; do
  if command -v "$cmd" >/dev/null 2>&1; then
    say "✓ $cmd gefunden"
  else
    warn "$cmd fehlt"
    missing=1
  fi
done
if [[ "$missing" -eq 1 ]]; then
  say ""
  say "Bitte installiere die fehlenden Werkzeuge und starte den Wizard neu:"
  step "uv:           curl -LsSf https://astral.sh/uv/install.sh | sh   (oder: brew install uv)"
  step "lk (CLI):     brew install livekit-cli"
  step "python3:      wird von uv bei Bedarf mitinstalliert"
  exit 1
fi
pause "Weiter mit Enter …"

# ── Stage 3: LiveKit Cloud anmelden ───────────────────────────────────────
stage "LiveKit Cloud anmelden"
say "Der Agent nutzt LiveKit Cloud (Modelle via LiveKit Inference laufen über"
say "dieselben Credentials). Die Anmeldung öffnet ein Browser-Fenster —"
say "bestätigen kannst nur du."
open_url "https://cloud.livekit.io/"
if confirm "Im Browser angemeldet? Dann starte ich jetzt 'lk cloud auth'"; then
  if ! lk cloud auth; then
    warn "'lk cloud auth' fehlgeschlagen — bitte manuell im Terminal ausführen."
    SKIPPED+=("LiveKit Cloud Auth (manuell: lk cloud auth)")
  fi
else
  warn "Übersprungen. Führe 'lk cloud auth' später manuell aus."
  SKIPPED+=("LiveKit Cloud Auth (manuell: lk cloud auth)")
fi
pause "Weiter mit Enter …"

# ── Stage 4: Credentials erfassen ─────────────────────────────────────────
stage "Credentials erfassen"
say "Die Credentials findest du im LiveKit-Cloud-Dashboard in deinem Projekt"
say "(Projekt-Einstellungen, Bereich API Keys/Credentials — die genaue Position"
say "kann sich mit Dashboard-Updates ändern)."
open_url "https://cloud.livekit.io/"
ask LIVEKIT_URL "LIVEKIT_URL (z. B. wss://mein-projekt.livekit.cloud):"
ask_secret LIVEKIT_API_KEY "LIVEKIT_API_KEY (Eingabe verborgen):"
ask_secret LIVEKIT_API_SECRET "LIVEKIT_API_SECRET (Eingabe verborgen):"
if [[ -z "${LIVEKIT_URL:-}" || -z "${LIVEKIT_API_KEY:-}" || -z "${LIVEKIT_API_SECRET:-}" ]]; then
  warn "Nicht alle Pflichtwerte wurden erfasst — .env ist unvollständig."
  SKIPPED+=("Vervollständige LIVEKIT_URL/API_KEY/API_SECRET in .env von Hand")
else
  write_env LIVEKIT_URL "$LIVEKIT_URL"
  write_env LIVEKIT_API_KEY "$LIVEKIT_API_KEY"
  write_env LIVEKIT_API_SECRET "$LIVEKIT_API_SECRET"
fi
ask TELESALES_MODEL "Modell [Enter = Default openai/gpt-live-1.1]:"
write_env TELESALES_MODEL "${TELESALES_MODEL:-openai/gpt-live-1.1}"
ask TELESALES_VOICE "Voice [Enter = Default marin]:"
write_env TELESALES_VOICE "${TELESALES_VOICE:-marin}"
pause "Weiter mit Enter …"

# ── Stage 5: Abhängigkeiten installieren ──────────────────────────────────
stage "Abhängigkeiten installieren"
say "Installiert livekit-agents, pytest u. a. in eine virtuelle Umgebung (.venv)."
if confirm "Jetzt 'uv sync' ausführen?"; then
  if ! uv sync; then
    warn "'uv sync' fehlgeschlagen — bitte manuell ausführen und Fehler prüfen."
    SKIPPED+=("Dependencies (manuell: uv sync)")
  fi
else
  warn "Übersprungen — später: uv sync"
  SKIPPED+=("Dependencies (manuell: uv sync)")
fi
pause "Weiter mit Enter …"

# ── Stage 6: Tests ausführen ──────────────────────────────────────────────
stage "Tests ausführen"
say "Zuerst die reinen Logik-Tests — deterministisch, kein LLM, keine Kosten:"
if confirm "'uv run pytest tests/test_core.py' ausführen?"; then
  if ! uv run pytest tests/test_core.py -q; then
    warn "Einige Logik-Tests sind fehlgeschlagen — Details siehe oben."
  fi
else
  note "Übersprungen — später: uv run pytest tests/test_core.py"
fi
if [[ -n "${LIVEKIT_API_KEY:-}" ]]; then
  say ""
  say "Danach die Framework-Tests: Sie rufen ein LLM über LiveKit Inference"
  say "auf (es entstehen geringe Nutzungskosten)."
  if confirm "'uv run pytest tests/agent' ausführen?"; then
    if ! uv run pytest tests/agent -q; then
      warn "Einige Framework-Tests sind fehlgeschlagen — Details siehe oben."
    fi
  else
    note "Übersprungen — später: uv run pytest tests/agent"
  fi
else
  note "Framework-Tests übersprungen (keine Credentials in dieser Shell)."
  note "Später: uv run pytest tests/agent   (lädt .env automatisch)"
fi

finish
say "Nächste Schritte:"
step "Agent lokal starten (Hot Reload):   lk agent dev"
step "Mit dem Agenten sprechen (2. Terminal):  lk agent console"
step "Gesprächs-Simulationen:            lk agent simulate audio --scenarios scenarios.yaml"
step "Deploy nach LiveKit Cloud:         lk agent create / lk agent deploy (kostet — Details vorher prüfen)"
note "Outbound-Telefonie: Für echte Anrufe brauchst du eine LiveKit Phone Number"
note "oder einen SIP-Trunk plus Dispatch-Regel (Docs: Telephony). Der Nummernkauf"
note "kostet — vor dem Kauf mit dem Auftraggeber klären."
