#!/usr/bin/env bash
# gate-anti-similarity.sh — Combined anti-repetition gate
# Usage: gate-anti-similarity.sh <LEAD_ID> [--report-only] [--navbar-only]
# Checks fonts, layouts, animations, banned timings, hero layout, navbar pattern
# Exit 0 on pass (or --report-only), exit 1 on failure

set -uo pipefail
BASE="/Users/felipemoreiralanna/Documents/GitHub/vendedor-de-sites-v2"

LEAD_ID="${1:-}"
if [ -z "$LEAD_ID" ]; then
  echo "ERROR: Usage: gate-anti-similarity.sh <LEAD_ID> [--report-only] [--navbar-only]"
  exit 1
fi

REPORT_ONLY=false
NAVBAR_ONLY=false
for arg in "${@:2}"; do
  case "$arg" in
    --report-only) REPORT_ONLY=true ;;
    --navbar-only) NAVBAR_ONLY=true ;;
  esac
done

CURRENT="$BASE/sites/$LEAD_ID"
FAILED=false

fail() {
  if [ "$REPORT_ONLY" = true ]; then
    echo "WARN: $1"
  else
    echo "BLOCKED: $1"
    FAILED=true
  fi
}

# --- Navigation pattern check (always runs) ---
echo "=== NAVIGATION PATTERN ==="
# Scan layout/ directory for navigation patterns instead of just Navbar.jsx
LAST_LAYOUT_DIR=$(ls -td "$BASE"/sites/*/src/components/layout/ 2>/dev/null | grep -v "$LEAD_ID" | head -1)
CURR_LAYOUT_DIR="$CURRENT/src/components/layout"

if [ -d "$LAST_LAYOUT_DIR" ] && [ -d "$CURR_LAYOUT_DIR" ]; then
  LAST_SITE=$(echo "$LAST_LAYOUT_DIR" | sed 's|.*/sites/||;s|/src/.*||')

  # Detect navigation patterns in any layout file
  LAST_NAV_PATTERN=""
  grep -rl "chapter\|dots\|markers" "$LAST_LAYOUT_DIR"/*.jsx 2>/dev/null && LAST_NAV_PATTERN="${LAST_NAV_PATTERN}chapter-dots "
  grep -rl "sidebar\|side-nav" "$LAST_LAYOUT_DIR"/*.jsx 2>/dev/null && LAST_NAV_PATTERN="${LAST_NAV_PATTERN}sidebar "
  grep -rl "overlay.*menu\|fullscreen.*menu" "$LAST_LAYOUT_DIR"/*.jsx 2>/dev/null && LAST_NAV_PATTERN="${LAST_NAV_PATTERN}overlay-menu "
  grep -rl "fixed top-0\|fixed left-0\|sticky" "$LAST_LAYOUT_DIR"/*.jsx 2>/dev/null && LAST_NAV_PATTERN="${LAST_NAV_PATTERN}fixed "
  grep -rl "backdrop-blur" "$LAST_LAYOUT_DIR"/*.jsx 2>/dev/null && LAST_NAV_PATTERN="${LAST_NAV_PATTERN}backdrop-blur "

  CURR_NAV_PATTERN=""
  grep -rl "chapter\|dots\|markers" "$CURR_LAYOUT_DIR"/*.jsx 2>/dev/null && CURR_NAV_PATTERN="${CURR_NAV_PATTERN}chapter-dots "
  grep -rl "sidebar\|side-nav" "$CURR_LAYOUT_DIR"/*.jsx 2>/dev/null && CURR_NAV_PATTERN="${CURR_NAV_PATTERN}sidebar "
  grep -rl "overlay.*menu\|fullscreen.*menu" "$CURR_LAYOUT_DIR"/*.jsx 2>/dev/null && CURR_NAV_PATTERN="${CURR_NAV_PATTERN}overlay-menu "
  grep -rl "fixed top-0\|fixed left-0\|sticky" "$CURR_LAYOUT_DIR"/*.jsx 2>/dev/null && CURR_NAV_PATTERN="${CURR_NAV_PATTERN}fixed "
  grep -rl "backdrop-blur" "$CURR_LAYOUT_DIR"/*.jsx 2>/dev/null && CURR_NAV_PATTERN="${CURR_NAV_PATTERN}backdrop-blur "

  echo "  Last ($LAST_SITE): $LAST_NAV_PATTERN"
  echo "  Current ($LEAD_ID): $CURR_NAV_PATTERN"

  # Compare normalized patterns
  LAST_SORTED=$(echo "$LAST_NAV_PATTERN" | tr ' ' '\n' | sort | tr '\n' ' ')
  CURR_SORTED=$(echo "$CURR_NAV_PATTERN" | tr ' ' '\n' | sort | tr '\n' ' ')
  if [ -n "$LAST_SORTED" ] && [ -n "$CURR_SORTED" ] && [ "$LAST_SORTED" = "$CURR_SORTED" ]; then
    fail "Navigation uses same pattern as last site ($LAST_SITE): $CURR_NAV_PATTERN. Change style."
  else
    echo "OK: Navigation has different pattern from last site"
  fi
else
  echo "INFO: No previous layout to compare (or current layout missing)"
fi

if [ "$NAVBAR_ONLY" = true ]; then
  if [ "$FAILED" = true ]; then exit 1; fi
  echo "=== NAVBAR-ONLY CHECK: PASS ==="
  exit 0
fi

# --- Fonts not repeated from last 3 sites ---
echo ""
echo "=== FONT REPETITION CHECK ==="
FONT_ISSUES=false
if [ -f "$CURRENT/src/main.jsx" ]; then
  CURR_FONTS=$(grep '@fontsource' "$CURRENT/src/main.jsx" 2>/dev/null | sed 's/.*@fontsource\///' | sed "s/[/\"';].*//" | tr '[:upper:]' '[:lower:]' | sort -u)
  for f in $(ls -td "$BASE"/sites/*/src/main.jsx 2>/dev/null | grep -v "$LEAD_ID" | head -3); do
    PREV_FONTS=$(grep '@fontsource' "$f" 2>/dev/null | sed 's/.*@fontsource\///' | sed "s/[/\"';].*//" | tr '[:upper:]' '[:lower:]' | sort -u)
    PREV_SITE=$(echo "$f" | sed 's|.*/sites/||;s|/src/main.jsx||')
    for font in $CURR_FONTS; do
      if echo "$PREV_FONTS" | grep -qw "$font" 2>/dev/null; then
        fail "Font '$font' already used in $PREV_SITE. Choose another."
        FONT_ISSUES=true
      fi
    done
  done
  if [ "$FONT_ISSUES" = false ]; then
    echo "OK: Fonts are original"
  fi
else
  echo "INFO: No main.jsx found for $LEAD_ID"
fi

# --- Layout diversity: 3+ different layout types ---
echo ""
echo "=== LAYOUT DIVERSITY ==="
SECTIONS_DIR="$CURRENT/src/components/sections"
if [ -d "$SECTIONS_DIR" ]; then
  SPLIT=$(grep -rl 'md:flex-row\|grid-cols-2' "$SECTIONS_DIR"/*.jsx 2>/dev/null | wc -l | tr -d ' ')
  GRID=$(grep -rl 'grid-cols-[34]' "$SECTIONS_DIR"/*.jsx 2>/dev/null | wc -l | tr -d ' ')
  CENTER=$(grep -rl 'text-center.*mx-auto\|items-center.*justify-center.*min-h' "$SECTIONS_DIR"/*.jsx 2>/dev/null | wc -l | tr -d ' ')
  BENTO=$(grep -rl 'grid-template\|bento\|masonry\|asymmetric\|2fr\|3fr' "$SECTIONS_DIR"/*.jsx 2>/dev/null | wc -l | tr -d ' ')
  OTHER=$(grep -rl 'scroll-snap\|timeline\|accordion\|sticky.*pin\|horizontal' "$SECTIONS_DIR"/*.jsx 2>/dev/null | wc -l | tr -d ' ')

  TYPES=0
  [ "$SPLIT" -gt 0 ] && TYPES=$((TYPES+1))
  [ "$GRID" -gt 0 ] && TYPES=$((TYPES+1))
  [ "$CENTER" -gt 0 ] && TYPES=$((TYPES+1))
  [ "$BENTO" -gt 0 ] && TYPES=$((TYPES+1))
  [ "$OTHER" -gt 0 ] && TYPES=$((TYPES+1))

  echo "Layout types: $TYPES (split=$SPLIT grid=$GRID center=$CENTER bento=$BENTO other=$OTHER)"
  if [ "$TYPES" -lt 3 ]; then
    fail "Only $TYPES layout types found. Need 3+ different types."
  fi
else
  echo "INFO: No sections directory found"
fi

# --- Animation diversity: 3+ different animation types ---
echo ""
echo "=== ANIMATION DIVERSITY ==="
if [ -d "$SECTIONS_DIR" ]; then
  ANIM_Y=$(grep -rl 'opacity.*0.*y:' "$SECTIONS_DIR"/*.jsx 2>/dev/null | wc -l | tr -d ' ')
  ANIM_SCALE=$(grep -rl 'scale' "$SECTIONS_DIR"/*.jsx 2>/dev/null | wc -l | tr -d ' ')
  ANIM_CLIP=$(grep -rl 'clipPath\|clip-path' "$SECTIONS_DIR"/*.jsx 2>/dev/null | wc -l | tr -d ' ')
  ANIM_ROTATE=$(grep -rl 'rotate' "$SECTIONS_DIR"/*.jsx 2>/dev/null | wc -l | tr -d ' ')
  ANIM_X=$(grep -rl 'opacity.*0.*x:' "$SECTIONS_DIR"/*.jsx 2>/dev/null | wc -l | tr -d ' ')
  ANIM_BLUR=$(grep -rl 'blur(' "$SECTIONS_DIR"/*.jsx 2>/dev/null | wc -l | tr -d ' ')

  ANIM_TYPES=0
  [ "$ANIM_Y" -gt 0 ] && ANIM_TYPES=$((ANIM_TYPES+1))
  [ "$ANIM_SCALE" -gt 0 ] && ANIM_TYPES=$((ANIM_TYPES+1))
  [ "$ANIM_CLIP" -gt 0 ] && ANIM_TYPES=$((ANIM_TYPES+1))
  [ "$ANIM_ROTATE" -gt 0 ] && ANIM_TYPES=$((ANIM_TYPES+1))
  [ "$ANIM_X" -gt 0 ] && ANIM_TYPES=$((ANIM_TYPES+1))
  [ "$ANIM_BLUR" -gt 0 ] && ANIM_TYPES=$((ANIM_TYPES+1))

  echo "Animation types: $ANIM_TYPES (translateY=$ANIM_Y scale=$ANIM_SCALE clip-path=$ANIM_CLIP rotate=$ANIM_ROTATE translateX=$ANIM_X blur=$ANIM_BLUR)"
  if [ "$ANIM_TYPES" -lt 3 ]; then
    fail "Only $ANIM_TYPES animation types found. Need 3+ different types."
  fi
else
  echo "INFO: No sections directory found"
fi

# --- Banned timings from old template ---
echo ""
echo "=== BANNED TIMINGS ==="
if [ -d "$CURRENT/src/components" ]; then
  TIMING_FAIL=false
  if grep -r "duration.*0\.8.*ease.*power3" "$CURRENT/src/components/ui/" 2>/dev/null | grep -q "y.*60"; then
    fail "ScrollReveal with old template timings detected (y:60 duration:0.8 power3.out)"
    TIMING_FAIL=true
  fi
  if grep -r "delay.*0\.08.*ease.*0\.25.*0\.46" "$CURRENT/src/components/" 2>/dev/null | grep -q "."; then
    fail "AnimatedText with old template timings detected (delay:i*0.08 ease:[0.25,0.46,0.45,0.94])"
    TIMING_FAIL=true
  fi
  if [ "$TIMING_FAIL" = false ]; then
    echo "OK: No banned timings found"
  fi
fi

# --- S1/Hero layout different from last site ---
echo ""
echo "=== S1/HERO LAYOUT ==="
# Try S1*.jsx first, fall back to Hero.jsx
LAST_S1=$(ls -td "$BASE"/sites/*/src/components/sections/S1*.jsx 2>/dev/null | grep -v "$LEAD_ID" | head -1)
[ -z "$LAST_S1" ] && LAST_S1=$(ls -td "$BASE"/sites/*/src/components/sections/Hero.jsx 2>/dev/null | grep -v "$LEAD_ID" | head -1)
CURR_S1=$(ls "$CURRENT"/src/components/sections/S1*.jsx 2>/dev/null | head -1)
[ -z "$CURR_S1" ] && CURR_S1="$CURRENT/src/components/sections/Hero.jsx"

if [ -f "$LAST_S1" ] && [ -f "$CURR_S1" ]; then
  LAST_SPLIT=$(grep -c "md:flex-row\|grid-cols-2" "$LAST_S1" 2>/dev/null || true)
  CURR_SPLIT=$(grep -c "md:flex-row\|grid-cols-2" "$CURR_S1" 2>/dev/null || true)
  LAST_FULL=$(grep -c "min-h-screen\|min-h-\[100" "$LAST_S1" 2>/dev/null || true)
  CURR_FULL=$(grep -c "min-h-screen\|min-h-\[100" "$CURR_S1" 2>/dev/null || true)

  LAST_SITE=$(echo "$LAST_S1" | sed 's|.*/sites/||;s|/src/.*||')
  if [ "$LAST_SPLIT" -gt 0 ] && [ "$CURR_SPLIT" -gt 0 ]; then
    fail "S1/Hero uses split layout — same as last site ($LAST_SITE). Change to another layout."
  elif [ "$LAST_FULL" -gt 0 ] && [ "$CURR_FULL" -gt 0 ] && [ "$LAST_SPLIT" -eq 0 ] && [ "$CURR_SPLIT" -eq 0 ]; then
    fail "S1/Hero uses fullscreen layout — same as last site ($LAST_SITE). Change to another layout."
  else
    echo "OK: S1/Hero has different layout from last site ($LAST_SITE)"
  fi
else
  echo "INFO: No previous S1/hero to compare (or current S1/hero missing)"
fi

# --- Final verdict ---
echo ""
if [ "$FAILED" = true ]; then
  echo "=== GATE ANTI-SIMILARITY: FAIL ==="
  exit 1
else
  echo "=== GATE ANTI-SIMILARITY: PASS ==="
  exit 0
fi
